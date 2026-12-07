"""Installer rollback boundary for a first AWG install after native Hiddify."""
import argparse
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path
import shutil
import subprocess

import hiddify_handoff
from recovery import UNITS

ROOT = Path('/data/awg-native')
UNIT_ROOT = Path('/etc/systemd/system')
OWNER = 'amnezia-unifi-hiddify-install'


def location(filesystem, path):
    return Path(filesystem) / str(path).lstrip('/')


@contextmanager
def ui_lock(filesystem):
    path = location(filesystem, '/run/awg-native-ui.lock')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def begin(destination, filesystem=Path('/')):
    """Record only a verified first-install transition; normal upgrades skip it."""
    destination, filesystem = Path(destination), Path(filesystem)
    root = location(filesystem, ROOT)
    if (root / 'manifest.json').exists():
        return False
    with ui_lock(filesystem):
        if hiddify_handoff.inspect(filesystem) is None:
            return False
        if root.exists() or root.is_symlink():
            raise ValueError('Existing Amnezia files need repair before transferring the Hiddify interface')
        for name in UNITS:
            unit = location(filesystem, UNIT_ROOT / name)
            if unit.exists() or unit.is_symlink():
                raise ValueError('An existing Amnezia service must be recovered before this first installation')
        if destination.is_symlink() or not destination.is_dir() or any(destination.iterdir()):
            raise ValueError('The installer rollback directory must be empty and private')
        destination.chmod(0o700)
        if not hiddify_handoff.snapshot(destination / 'hiddify', filesystem):
            raise ValueError('Hiddify interface changed before the installation snapshot')
        state = {'schema': 1, 'owner': OWNER, 'new_awg_root': True}
        (destination / 'state.json').write_text(json.dumps(state) + '\n')
        (destination / 'state.json').chmod(0o600)
        return True


def rollback(destination, filesystem=Path('/'), run=subprocess.run):
    """Restore Hiddify and retain the newly created AWG files for diagnostics."""
    destination, filesystem = Path(destination), Path(filesystem)
    marker = destination / 'state.json'
    if marker.is_symlink() or not marker.is_file():
        raise ValueError('Installer rollback ownership is unavailable')
    if json.loads(marker.read_text()) != {'schema': 1, 'owner': OWNER, 'new_awg_root': True}:
        raise ValueError('Installer rollback ownership is invalid')
    if (destination / 'failed-awg').exists() or (destination / 'failed-units').exists():
        raise ValueError('Installer rollback has already retained component files')
    run(['systemctl', 'disable', '--now', *UNITS], capture_output=True, check=False)
    if run(['systemctl', 'is-active', '--quiet', *UNITS], capture_output=True).returncode == 0:
        raise RuntimeError('Amnezia services are still active; the private rollback snapshot was retained')
    with ui_lock(filesystem):
        hiddify_handoff.restore(destination / 'hiddify', filesystem)
        run(['nginx', '-t'], capture_output=True, check=True)
        run(['systemctl', 'reload', 'nginx'], capture_output=True, check=True)
        root = location(filesystem, ROOT)
        if root.is_symlink():
            raise ValueError('Amnezia directory changed during installation; rollback files retained')
        if root.exists():
            # Retain even a connection created during the brief shared-UI
            # interval; do not recursively delete any newly entered settings.
            shutil.move(str(root), str(destination / 'failed-awg'))
        saved = destination / 'failed-units'
        saved.mkdir(mode=0o700)
        for name in UNITS:
            unit = location(filesystem, UNIT_ROOT / name)
            if unit.exists() or unit.is_symlink():
                shutil.move(str(unit), str(saved / name))
        run(['systemctl', 'daemon-reload'], capture_output=True, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--begin', type=Path)
    action.add_argument('--rollback', type=Path)
    options = parser.parse_args()
    try:
        if options.begin is not None:
            begin(options.begin)
        else:
            rollback(options.rollback)
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error))
