#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
. "$HERE/console.sh"
ui_init uninstall 0.3.6

check_uninstall() {
 [ "$(id -u)" = 0 ] || { echo 'Run the uninstaller as root over SSH on the gateway.'; exit 1; }
 case "${1-}" in ''|--purge) ;; *) echo 'Usage: uninstall.sh [--purge]'; exit 1;; esac
 [ "$#" -le 1 ] || { echo 'Usage: uninstall.sh [--purge]'; exit 1; }
 exec 9>/run/awg-native-recovery.lock
 flock -w 120 9 || { echo 'Another panel operation is still running.'; exit 1; }
}
ui_run 'Checking installation' check_uninstall "$@"
ui_run 'Removing panel' python3 "$HERE/uninstall.py" "$@"
ui_success 'Panel removed'
if [ "${1-}" = --purge ]; then
 ui_note 'Configurations and keys removed.'
else
 ui_note 'Configurations and keys retained in /data/awg-native.'
fi
ui_note 'Remove associated VPN profiles and policies separately in UniFi.'
ui_note 'Refresh the UniFi page.'
printf '\n' >&3
