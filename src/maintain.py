"""Restore known assets; detach the UI when UniFi changes incompatibly."""
import fcntl
import hashlib
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile
from compatibility import check_system, ui_context
import hiddify_handoff

ROOT = Path('/data/awg-native')
NGINX = Path('/data/unifi-core/config/http/shared-runnable-network.conf')
BLOCK = r'\n# AWG-NATIVE-BEGIN.*?# AWG-NATIVE-END\n'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace(path, data, mode=0o644):
    temp = path.with_name(path.name + '.awg-tmp')
    temp.write_bytes(data)
    temp.chmod(mode)
    temp.replace(path)


def nginx_update(path, content):
    before = path.read_text()
    if before == content:
        return
    replace(path, content.encode())
    if subprocess.run(['nginx', '-t'], capture_output=True).returncode:
        replace(path, before.encode())
        raise ValueError('nginx validation failed; restored previous configuration')
    subprocess.run(['systemctl', 'reload', 'nginx'], check=True, capture_output=True)


def detach(root, manifest, nginx, filesystem=Path('/')):
    # Only undo our recognized patches. Updated vendor files are never replaced
    # with backups from an older Network/OS build.
    for item in manifest:
        path, backup = Path(filesystem) / item['target'].lstrip('/'), root / 'backup' / item['source']
        if (path.is_file() and digest(path) in item['allowed']
                and digest(path) != item['original'] and backup.is_file()
                and digest(backup) == item['original']):
            replace(path, backup.read_bytes())
    if nginx.is_file():
        nginx_update(nginx, re.sub(BLOCK, '\n', nginx.read_text(), flags=re.S))


def maintain(root=ROOT, nginx=NGINX, *, filesystem=Path('/')):
    root, filesystem = Path(root), Path(filesystem)
    nginx = filesystem / str(NGINX).lstrip('/') if nginx == NGINX else Path(nginx)
    manifest = json.loads((root / 'manifest.json').read_text())
    try:
        build = json.loads((root / 'ui-build.json').read_text())
    except (ValueError, OSError, KeyError):
        # Preserve the existing AWG detach behavior, but never undo a still
        # independently owned Hiddify interface without a verified handoff.
        if not (filesystem / hiddify_handoff.OWNED.lstrip('/')).exists():
            detach(root, manifest, nginx, filesystem)
        raise
    handoff = hiddify_handoff.for_install(root, filesystem) if 'hiddify_handoff' in build else None
    try:
        check_system()
        if ui_context(manifest, filesystem) != build.get('context'):
            raise ValueError('Network interface dependencies changed; compatibility must be checked.')
        for item in manifest:
            if digest(filesystem / item['target'].lstrip('/')) not in item['allowed']:
                raise ValueError('Unknown UniFi asset: ' + Path(item['target']).name)
            if digest(root / item['source']) not in item['allowed']:
                raise ValueError('Panel asset checksum failed: ' + item['source'])
    except (ValueError, OSError, KeyError):
        if not handoff:
            detach(root, manifest, nginx, filesystem)
        raise
    if handoff:
        _handoff(root, manifest, nginx, filesystem, build, handoff)
    else:
        _publish(root, manifest, nginx, filesystem)


def _publish(root, manifest, nginx, filesystem, handoff=None):
    changed = False
    for item in manifest:
        path, data = filesystem / item['target'].lstrip('/'), (root / item['source']).read_bytes()
        if path.read_bytes() != data:
            replace(path, data)
            changed = True
    revision_path = root / 'asset-revision'
    if changed or not revision_path.exists():
        replace(revision_path, (secrets.token_hex(8) + '\n').encode(), 0o600)
    revision = revision_path.read_text().strip()
    if not re.fullmatch(r'[0-9a-f]{16}', revision):
        raise ValueError('Invalid asset revision')
    loader = root / 'cache-loader.js'
    versions = {'/app-assets/network/react/js/' + Path(x['target']).name:
                digest(root / x['source'])[:16] + '-' + revision
                for x in manifest if x['source'].endswith('.js')}
    content = loader.read_text()
    updated = re.sub(r'const versions=.*?;', lambda _: 'const versions=' + json.dumps(versions) + ';', content, count=1)
    if updated != content:
        replace(loader, updated.encode())
    if not nginx.exists():
        raise ValueError('UniFi nginx configuration not ready')
    content, route = nginx.read_text(), (root / 'route.conf').read_text()
    if handoff:
        content = hiddify_handoff.remove_route(handoff, content)
    updated = re.sub(BLOCK, lambda _: route, content, flags=re.S) if '# AWG-NATIVE-BEGIN' in content else content + route
    nginx_update(nginx, updated)


def _handoff(root, manifest, nginx, filesystem, build, plan):
    temporary = Path(tempfile.mkdtemp(prefix='awg-hiddify-ui-'))
    keep = False
    try:
        before = {name: ((root / name).read_bytes(), (root / name).stat().st_mode & 0o777)
                  for name in ('cache-loader.js', 'asset-revision', 'ui-build.json')}
        hiddify_handoff.snapshot(temporary, filesystem, expected_fingerprint=plan['fingerprint'])
        try:
            _publish(root, manifest, nginx, filesystem, plan)
            if hiddify_handoff.API.findall(nginx.read_text()) != [plan['api']]:
                raise ValueError('Hiddify API route changed during UI handoff')
            hiddify_handoff.complete(plan, filesystem)
            build = {key: value for key, value in build.items() if key != 'hiddify_handoff'}
            replace(root / 'ui-build.json', json.dumps(build).encode(), 0o600)
        except Exception as error:
            try:
                hiddify_handoff.restore(temporary, filesystem)
                for name, (data, mode) in before.items():
                    replace(root / name, data, mode)
                if subprocess.run(['nginx', '-t'], capture_output=True).returncode:
                    raise ValueError('Restored nginx configuration could not be verified')
                subprocess.run(['systemctl', 'reload', 'nginx'], check=True, capture_output=True)
            except Exception as restore_error:
                keep = True
                raise ValueError('Hiddify UI handoff and restoration did not finish; private snapshot retained at '
                                 + str(temporary)) from restore_error
            raise ValueError('Hiddify UI handoff failed; previous interface and nginx files restored') from error
    finally:
        if not keep:
            shutil.rmtree(temporary)


if __name__ == '__main__':
    with open('/run/awg-native-ui.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            maintain()
        except (ValueError, OSError, KeyError) as error:
            raise SystemExit(str(error))
