"""Transfer only a verified independent Hiddify native UI to the AWG compositor.

Hiddify's staged module, API, subscriptions, connections and service files are
never changed here. The installer holds the lifecycle lock; publishing also
holds the shared UI lock. Inspection is read-only, including during --check.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re

from compatibility import ui_context

HID = '/data/hiddify-native'
OWNED = HID + '/native-ui'
NGINX = '/data/unifi-core/config/http/shared-runnable-network.conf'
LOADER = '/usr/share/hiddify-unifi-panel/cache-loader.js'
BASE = '/usr/lib/unifi/webapps/ROOT/app-unifi'
PORTAL = '/usr/share/unifi-core/app/node_modules/@ubnt/unifi-portal/dist/local/index.html'
CACHE = '<script src="/proxy/network/hiddify-native/cache-loader.js" data-hiddify-native="cache"></script>'
BEGIN, END = '# HIDDIFY-UI-BEGIN', '# HIDDIFY-UI-END'
BLOCK = re.compile(r'(?:\n)?# HIDDIFY-UI-BEGIN\n.*?# HIDDIFY-UI-END\n?', re.S)
API = re.compile(r'# HIDDIFY-NATIVE-BEGIN\n.*?# HIDDIFY-NATIVE-END', re.S)
SOURCES = {'settings.js', 'vpn-layout.js', 'portal-index.html'}
SHA = re.compile(r'[a-f0-9]{64}\Z')
SNAPSHOT_OWNER = 'amnezia-unifi-hiddify-handoff'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def path(filesystem, name):
    return Path(filesystem) / name.lstrip('/')


def read(file):
    if file.is_symlink() or not file.is_file() or file.stat().st_size > 32 * 1024 * 1024:
        raise ValueError('Hiddify native UI file is missing, symlinked or oversized: ' + file.name)
    return file.read_bytes()


def _json(file):
    raw = read(file)
    if len(raw) > 262144:
        raise ValueError('Hiddify native UI metadata is oversized')
    return json.loads(raw)


def _directory(file):
    if file.is_symlink() or not file.is_dir():
        raise ValueError('Hiddify native UI directory ownership is unavailable')


def _route(manifest):
    locations = [('/app-assets/network/react/js/' + Path(item['target']).name, item['target'])
                 for item in manifest if item['source'].endswith('.js')]
    locations.append(('/proxy/network/hiddify-native/cache-loader.js', LOADER))
    text = '\n' + BEGIN + '\n'
    for url, target in locations:
        text += ('location = ' + url + ' {\n'
                 '    include /usr/share/unifi-core/http/cors.conf;\n'
                 '    include /usr/share/unifi-core/http/security.conf;\n'
                 '    include /usr/share/unifi-core/http/auth.conf;\n'
                 '    include /usr/share/unifi-core/http/proxy.conf;\n'
                 '    alias ' + target + ';\n'
                 '    default_type application/javascript;\n'
                 '    expires off;\n'
                 '    add_header Cache-Control "no-store" always;\n}\n')
    return text + END + '\n'


def inspect(filesystem=Path('/')):
    """Return verified originals and an immutable fingerprint, or None."""
    filesystem = Path(filesystem)
    owned, nginx, loader = (path(filesystem, value) for value in (OWNED, NGINX, LOADER))
    if not owned.exists() and not owned.is_symlink():
        if loader.exists() or loader.is_symlink() or nginx.is_file() and BEGIN.encode() in read(nginx):
            raise ValueError('Independent Hiddify UI ownership metadata is missing')
        return None
    for directory in (path(filesystem, HID), owned, owned / 'backup', path(filesystem, HID + '/ui'), loader.parent):
        _directory(directory)
    manifest_raw = read(owned / 'manifest.json')
    if len(manifest_raw) > 262144:
        raise ValueError('Hiddify native UI manifest is oversized')
    manifest, build = json.loads(manifest_raw), _json(owned / 'ui-build.json')
    if not isinstance(manifest, list) or not 2 <= len(manifest) <= 3 or not isinstance(build, dict):
        raise ValueError('Independent Hiddify UI manifest is invalid')
    names, targets, originals, published, files = set(), {}, {}, {}, {}
    for item in manifest:
        if not isinstance(item, dict):
            raise ValueError('Independent Hiddify UI asset is invalid')
        source, target, original, allowed = (item.get(key) for key in ('source', 'target', 'original', 'allowed'))
        stem = 'settings-vpn-layout' if source == 'vpn-layout.js' else 'settings'
        valid = target == PORTAL if source == 'portal-index.html' else isinstance(target, str) and re.fullmatch(
            re.escape(BASE) + '/react/js/' + stem + r'\.[A-Za-z0-9]+\.js', target)
        if (not isinstance(source, str) or source not in SOURCES or source in names or not valid or target in targets.values()
                or not isinstance(original, str) or not SHA.fullmatch(original)
                or not isinstance(allowed, list) or not 1 <= len(allowed) <= 4 or original not in allowed
                or any(not isinstance(value, str) or not SHA.fullmatch(value) for value in allowed)):
            raise ValueError('Independent Hiddify UI target or checksum is invalid')
        names.add(source)
        targets[source] = target
        originals[source] = read(owned / 'backup' / source)
        if sha(originals[source]) != original:
            raise ValueError('Independent Hiddify UI original backup is corrupted')
        if any(marker in originals[source] for marker in (b'HIDDIFY-NATIVE-ADAPTER', b'AWG-NATIVE-ADAPTER',
                                                         b'data-hiddify-native=', b'data-awg-native=')):
            raise ValueError('Independent Hiddify UI backup is not an unmodified original')
        current, generated = read(path(filesystem, target)), read(owned / source)
        if current != generated or sha(current) not in allowed:
            raise ValueError('Published Hiddify native UI differs from its owned generated asset')
        published[source] = sha(current)
        files[target] = current
        files[OWNED + '/' + source] = generated
        files[OWNED + '/backup/' + source] = originals[source]
    if not {'settings.js', 'portal-index.html'} <= names:
        raise ValueError('Independent Hiddify UI manifest is incomplete')
    expected = names | {'manifest.json', 'ui-build.json', 'route.conf', 'cache-loader.js', 'backup'}
    if (set(file.name for file in owned.iterdir()) != expected
            or any(file.is_symlink() for file in owned.iterdir())
            or set(file.name for file in (owned / 'backup').iterdir()) != names):
        raise ValueError('Independent Hiddify UI directory contains unrecognized files')
    module = read(path(filesystem, HID + '/ui/native-panel.js'))
    module_meta = _json(path(filesystem, HID + '/ui/native-panel.json'))
    if (not 1 <= len(module) <= 160000 or not module.startswith(b'"use strict";\ni.d(t,{A:()=>Panel});')
            or b'const React=i(602086)' not in module
            or module_meta != {'schema': 1, 'name': 'iskyneon/hiddify-unifi', 'sha256': sha(module)}):
        raise ValueError('Staged Hiddify native module integrity failed')
    context = ui_context(manifest, filesystem)
    active = _json(path(filesystem, BASE + '/manifest.json')).get('prefetch', [])
    if any('react/js/' + Path(target).name not in active for source, target in targets.items() if source.endswith('.js')):
        raise ValueError('Hiddify native UI no longer belongs to the active Network build')
    # AWG also labels its native VPN Client rows. Include that otherwise stock
    # chunk in the installer's rollback, although Hiddify never patched it.
    if 'vpn-layout.js' in names:
        clients = [value for value in active if isinstance(value, str) and re.fullmatch(
            r'react/js/settings-vpn-client\.[A-Za-z0-9]+\.js', value)]
        if len(clients) != 1:
            raise ValueError('Active native VPN Client chunk is unavailable')
        files[BASE + '/' + clients[0]] = read(path(filesystem, BASE + '/' + clients[0]))
    if (type(build.get('schema')) is not int or build['schema'] != 1 or build.get('owner') != 'hiddify-unifi-native-ui'
            or build.get('manifest_sha256') != sha(manifest_raw) or build.get('module_sha256') != sha(module)
            or build.get('context') != context or build.get('assets') != published):
        raise ValueError('Independent Hiddify UI ownership proof is invalid or stale')
    nginx_bytes = read(nginx)
    content = nginx_bytes.decode()
    if '# AWG-NATIVE-BEGIN' in content or '# AWG-NATIVE-END' in content:
        raise ValueError('Existing AWG native UI ownership must be reconciled before handoff')
    match, api = BLOCK.search(content), API.search(content)
    route = _route(manifest)
    if (content.count(BEGIN) != 1 or content.count(END) != 1 or match is None or match.group() != route
            or sha(route.encode()) != build.get('route_sha256') or read(owned / 'route.conf') != route.encode()
            or content.count('# HIDDIFY-NATIVE-BEGIN') != 1 or content.count('# HIDDIFY-NATIVE-END') != 1 or api is None
            or 'location /proxy/network/hiddify-native/api/' not in api.group()
            or 'unix:/run/hiddify-unifi-panel/admin.sock:' not in api.group()):
        raise ValueError('Independent Hiddify UI or API nginx ownership is invalid')
    loader_bytes = read(loader)
    if loader_bytes != read(owned / 'cache-loader.js') or sha(loader_bytes) != build.get('loader_sha256'):
        raise ValueError('Independent Hiddify cache loader was modified')
    if files[PORTAL].count(CACHE.encode()) != 1:
        raise ValueError('Independent Hiddify portal loader is missing or duplicated')
    for name in ('manifest.json', 'ui-build.json', 'route.conf', 'cache-loader.js'):
        files[OWNED + '/' + name] = read(owned / name)
    files[NGINX], files[LOADER] = nginx_bytes, loader_bytes
    fingerprint = sha(json.dumps({'files': {name: sha(data) for name, data in files.items()},
                                  'module': sha(module)}, sort_keys=True).encode())
    return {'originals': originals, 'targets': targets, 'published': published, 'files': files,
            'fingerprint': fingerprint, 'route': route, 'api': api.group(), 'module_sha256': sha(module)}


def for_install(root, filesystem=Path('/')):
    """Existing AWG installations retain their normal ownership path."""
    root = Path(root)
    if not (root / 'manifest.json').exists():
        return inspect(filesystem)
    build = _json(root / 'ui-build.json') if (root / 'ui-build.json').is_file() else {}
    if 'hiddify_handoff' not in build:
        return None
    plan = inspect(filesystem)
    if plan is None or plan['fingerprint'] != build['hiddify_handoff']:
        raise ValueError('Pending Hiddify UI handoff no longer matches the verified installation')
    return plan


def remove_route(plan, content):
    if content.count(plan['route']) != 1 or API.findall(content) != [plan['api']]:
        raise ValueError('Hiddify nginx routes changed during UI handoff')
    return content.replace(plan['route'], '', 1)


def complete(plan, filesystem=Path('/')):
    """Retire only exact UI files already recorded by inspection."""
    names = [name for name in plan['files'] if name.startswith(OWNED + '/') or name == LOADER]
    for name in names:
        if read(path(filesystem, name)) != plan['files'][name]:
            raise ValueError('Hiddify native UI metadata changed during handoff')
    if sha(read(path(filesystem, HID + '/ui/native-panel.js'))) != plan['module_sha256']:
        raise ValueError('Staged Hiddify module changed during handoff')
    if _json(path(filesystem, HID + '/ui/native-panel.json')) != {
            'schema': 1, 'name': 'iskyneon/hiddify-unifi', 'sha256': plan['module_sha256']}:
        raise ValueError('Staged Hiddify module ownership changed during handoff')
    for name in names:
        path(filesystem, name).unlink()
    path(filesystem, OWNED + '/backup').rmdir()
    path(filesystem, OWNED).rmdir()


def _write(file, data, mode):
    if file.is_symlink():
        raise ValueError('UI rollback target is symlinked')
    file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = file.with_name(file.name + '.handoff-tmp')
    if temporary.exists() or temporary.is_symlink():
        raise ValueError('UI handoff temporary file already exists')
    try:
        with temporary.open('xb') as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(file)
    finally:
        temporary.unlink(missing_ok=True)


def snapshot(destination, filesystem=Path('/'), *, expected_fingerprint=None):
    """Capture the UI handoff for an installer's outer rollback transaction."""
    plan = inspect(filesystem)
    if plan is None:
        return False
    if expected_fingerprint is not None and plan['fingerprint'] != expected_fingerprint:
        raise ValueError('Hiddify native UI changed before the rollback snapshot')
    destination = Path(destination)
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    if destination.is_symlink() or any(destination.iterdir()):
        raise ValueError('Hiddify handoff snapshot must use an empty private directory')
    destination.chmod(0o700)
    entries = []
    for index, (name, data) in enumerate(sorted(plan['files'].items())):
        mode = path(filesystem, name).stat().st_mode & 0o777
        _write(destination / str(index), data, 0o600)
        entries.append({'target': name, 'sha256': sha(data), 'mode': mode})
    _write(destination / 'index.json', (json.dumps({'owner': SNAPSHOT_OWNER, 'schema': 1,
                                                  'files': entries}, sort_keys=True) + '\n').encode(), 0o600)
    return True


def _snapshot_target(name):
    if name in (NGINX, LOADER, PORTAL):
        return True
    if re.fullmatch(re.escape(BASE) + r'/react/js/settings(?:-vpn-(?:layout|client))?\.[A-Za-z0-9]+\.js', name):
        return True
    return name in {OWNED + '/' + value for value in SOURCES | {'manifest.json', 'ui-build.json', 'route.conf', 'cache-loader.js'}} | {
        OWNED + '/backup/' + value for value in SOURCES}


def restore(destination, filesystem=Path('/')):
    """Restore all captured UI bytes before the caller reloads nginx."""
    destination = Path(destination)
    _directory(destination)
    record = _json(destination / 'index.json')
    if (not isinstance(record, dict) or record.get('owner') != SNAPSHOT_OWNER or record.get('schema') != 1
            or not isinstance(record.get('files'), list) or not 10 <= len(record['files']) <= 20):
        raise ValueError('Hiddify handoff snapshot ownership is invalid')
    prepared, targets = [], set()
    for index, item in enumerate(record['files']):
        if not isinstance(item, dict):
            raise ValueError('Hiddify handoff snapshot entry is invalid')
        name, mode = item.get('target'), item.get('mode')
        if (not isinstance(name, str) or not _snapshot_target(name) or name in targets
                or type(mode) is not int or mode < 0 or mode & ~0o777):
            raise ValueError('Hiddify handoff snapshot target is invalid')
        data = read(destination / str(index))
        if sha(data) != item.get('sha256'):
            raise ValueError('Hiddify handoff snapshot checksum failed')
        targets.add(name)
        prepared.append((path(filesystem, name), data, mode))
    for file, data, mode in prepared:
        _write(file, data, mode)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Snapshot or restore a verified Hiddify UI handoff')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--snapshot', type=Path)
    action.add_argument('--restore', type=Path)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('Root required for UI handoff snapshots')
    if args.snapshot:
        print('Hiddify UI snapshot saved' if snapshot(args.snapshot) else 'No independent Hiddify UI handoff needed')
    else:
        restore(args.restore)
        print('Hiddify UI snapshot restored; nginx reload required')
