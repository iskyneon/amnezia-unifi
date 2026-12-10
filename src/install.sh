#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=/data/awg-native
. "$HERE/console.sh"
ui_init install 0.5.3
AWG_INSTALL_SNAPSHOT=''

install_exit() {
 status=$1
 trap - 0
 if [ -n "$AWG_INSTALL_SNAPSHOT" ]; then
  if [ "$status" -ne 0 ] && [ -f "$AWG_INSTALL_SNAPSHOT/state.json" ]; then
   if python3 "$HERE/install_handoff.py" --rollback "$AWG_INSTALL_SNAPSHOT" >>"$AWG_UI_LOG" 2>&1; then
    printf '  Previous Hiddify interface restored.\n' >&3
   else
    printf '  Interface recovery needs attention; rollback files retained.\n' >&3
   fi
   printf '  Recovery files: %s\n' "$AWG_INSTALL_SNAPSHOT" >&3
  else
   rm -rf -- "$AWG_INSTALL_SNAPSHOT"
  fi
 fi
 ui_exit "$status"
}
trap 'install_exit "$?"' 0

check_install() {
[ "$(id -u)" = 0 ] || { echo "Run the installer as root over SSH on the gateway."; exit 1; }
for tool in python3 ip wg systemctl curl iptables conntrack nginx openssl ubios-udapi-client flock sha256sum; do
 command -v "$tool" >/dev/null || { echo "Missing component: $tool"; exit 1; }
done
exec 9>/run/awg-native-recovery.lock
flock -w 120 9 || { echo 'Another panel operation is still running.'; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo "An ARM64 device is required."; exit 1; }
[ -c /dev/net/tun ] || { echo "TUN device is unavailable."; exit 1; }
if [ -f "$ROOT/active.conf" ]; then
 echo 'Migration of the legacy single connection is not supported in this experimental build.'
 exit 1
fi
python3 "$HERE/prepare_install.py" --check
if [ ! -f "$ROOT/service.py" ]; then
 if ip netns list | awk '{print $1}' | grep -qx awgm; then echo 'The name awgm is already in use.'; exit 1; fi
 python3 - <<'PY'
import socket
for port in range(52001, 52005):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.bind(('127.0.0.1', port))
        except OSError:
            raise SystemExit(f'Internal UDP port 127.0.0.1:{port} is already in use.')
PY
fi
}

install_components() {
umask 077
AWG_INSTALL_SNAPSHOT=$(mktemp -d /tmp/awg-hiddify-install.XXXXXX)
python3 "$HERE/install_handoff.py" --begin "$AWG_INSTALL_SNAPSHOT"
systemctl stop awg-native-recover.timer awg-native-recover.service 2>/dev/null || true
systemctl stop awg-native-maintain.timer awg-native-maintain.service awg-native-panel.service awg-native.service 2>/dev/null || true
python3 "$HERE/prepare_install.py"
python3 "$HERE/remove_legacy_ha.py"
mkdir -p "$ROOT/bin" "$ROOT/connections"
chmod 700 "$ROOT/connections"
install -m 755 "$HERE/bin/awg" "$HERE/bin/amneziawg-go" "$ROOT/bin/"
for file in compatibility.py config_parser.py service.py maintain.py uninstall.py uninstall.sh console.sh panel_service.py panel_common.py remote_access.py telemetry.py remove_legacy_ha.py recovery.py recover.sh ui_adapter.py prepare_install.py portal_compatibility.py hiddify_handoff.py; do
 install -m 700 "$HERE/$file" "$ROOT/$file"
done
install -m 644 "$HERE/awg-native-panel.service" /etc/systemd/system/awg-native-panel.service
install -m 644 "$HERE/awg-native-remote.service" /etc/systemd/system/awg-native-remote.service
install -m 644 "$HERE/awg-native-recover.service" /etc/systemd/system/awg-native-recover.service
install -m 644 "$HERE/awg-native-recover.timer" /etc/systemd/system/awg-native-recover.timer
install -m 600 "$HERE/route.conf" "$ROOT/route.conf.template"
for file in cache-loader.js refresh.html remote.html remote.js remote.css panel-module.js settings-panel.js statistics-panel.js; do install -m 644 "$HERE/$file" "$ROOT/$file"; done
cat > /etc/systemd/system/awg-native.service <<'UNIT'
[Unit]
Description=AmneziaWG Client for UniFi (experimental panel)
After=network-online.target unifi-core.service unifi.service nginx.service
[Service]
Type=simple
RuntimeDirectory=awg-native
RuntimeDirectoryMode=0750
Group=nginx
UMask=0077
Environment=GOMEMLIMIT=96MiB
ExecStartPre=/usr/bin/python3 /data/awg-native/compatibility.py
ExecStart=/usr/bin/python3 /data/awg-native/service.py
Restart=on-failure
RestartSec=5
TimeoutStopSec=45
[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/awg-native-maintain.service <<'UNIT'
[Unit]
Description=Maintain tested AmneziaWG panel assets
After=unifi-core.service nginx.service
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /data/awg-native/maintain.py
UNIT
cat > /etc/systemd/system/awg-native-maintain.timer <<'UNIT'
[Unit]
Description=Restore AmneziaWG routes after UniFi regenerates nginx config
[Timer]
OnBootSec=45s
OnUnitActiveSec=15s
Unit=awg-native-maintain.service
[Install]
WantedBy=timers.target
UNIT
}

start_panel() {
python3 "$ROOT/maintain.py"
python3 "$ROOT/recovery.py" --register
systemctl daemon-reload
systemctl enable --now awg-native.service awg-native-maintain.timer awg-native-panel.service awg-native-recover.timer
systemctl enable awg-native-recover.service
systemctl is-active --quiet awg-native.service awg-native-panel.service awg-native-maintain.timer awg-native-recover.timer
}

ui_run 'Checking compatibility' check_install
ui_run 'Checking existing VPN profiles' sh -c 'python3 "$1/service.py" --check-existing' sh "$HERE"
ui_run 'Installing components' install_components
ui_run 'Starting panel' start_panel
ui_success 'Panel installed'
ui_note 'UniFi Network → Settings → VPN → AmneziaWG Client'
printf '\n' >&3
