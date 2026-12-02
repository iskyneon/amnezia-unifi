# Amnezia UniFi

![Amnezia UniFi panel](assets/panel.png)

**Native AmneziaWG 3.1 VPN client integration for UniFi gateways.**

Manage up to four VPN connections, assign native UniFi routing policies, configure automatic failover, and monitor traffic statistics, availability history and recovery.

[![version](https://img.shields.io/github/v/release/iskyneon/amnezia-unifi?label=version&color=blue)](https://github.com/iskyneon/amnezia-unifi/releases/latest)
![protocol](https://img.shields.io/badge/AmneziaWG-3.1-blue)
![platform](https://img.shields.io/badge/platform-UniFi%20OS-informational)
![architecture](https://img.shields.io/badge/architecture-ARM64-informational)
![network](https://img.shields.io/badge/network-IPv4-informational)
[![build](https://github.com/iskyneon/amnezia-unifi/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/iskyneon/amnezia-unifi/actions/workflows/release.yml)

---

## Compatibility

| Gateway | UniFi OS | Network |
| --- | --- | --- |
| UCG Ultra | 5.1.33 | 10.6.101 |
| UDR7 | 5.1.34 | 10.6.109 |
| UDM | 5.1.33 | 10.6.101 |
| UDM Pro | 5.1.34 / 6.0.17 | 10.6.109 / 11.0.99 |
| UDM Pro Max | 6.0.17 | 11.0.99 |


These are reference combinations, not a guarantee of compatibility for every build. The installer checks the actual Network and OS interface assets. Use the local gateway IP, not unifi.ui.com. Back up the gateway, retain root SSH access and avoid unattended OS/Network upgrades until verified. This is an independent experimental integration, not an official Ubiquiti product.

## Install or upgrade

Run as root over SSH:

```sh
curl -fsSL https://raw.githubusercontent.com/iskyneon/amnezia-unifi/main/install.sh -o /tmp/awg-install.sh
sh /tmp/awg-install.sh
```

The downloader selects the version-specific release installer and verifies its SHA-256 checksum. No compiler is required on the gateway. Installed files are under /data/awg-native; original UI assets are backed up. Upgrade from 0.3.x by repeating installation; existing connection settings and keys are retained. For 0.2.x, export configurations, remove associated policies and profiles, uninstall the old integration with --purge, then reinstall.

## Configure

1. Export a native AWG 3.1 .conf from your server or provider.
2. Open the local UniFi Network interface: Settings → VPN → AmneziaWG Client.
3. Add a connection and import its configuration.
4. Assign the automatically created native WireGuard profile to UniFi routing policies and enable Kill Switch.
5. Optionally add a separate connection with its own key and select it as backup.

Failover retains the native routing profile. Connectivity checks require 1.1.1.1 in AllowedIPs. Configure client DNS in UniFi; the imported file does not configure LAN DNS. IPv6 tunneling is not supported. The four active-client limit includes other UniFi VPN clients.

## Architecture and recovery

The native WireGuard profile connects to a local adapter; the AWG userspace engine runs in an isolated network namespace. The integration manages the engine, routing, panel, statistics and failover. Recovery services restore supported integration assets after disruption. Remote panel access is optional and disabled by default; it uses separate authentication, an IP/subnet allowlist and self-signed HTTPS. A reachable address and port are required.

If the menu is missing, use the local console address, refresh browser assets and check compatibility before reinstalling. Useful diagnostics:

```sh
systemctl status awg-native-panel.service awg-native-recover.timer
journalctl -u awg-native-panel.service -u awg-native-recover.service -n 100 --no-pager
/data/awg-native/bin/awg --version
/data/awg-native/bin/amneziawg-go --version
```

Redact private keys and credentials before reporting issues.

## Uninstall

Remove or reassign associated routing policies and VPN profiles first.

```sh
sh /data/awg-native/uninstall.sh
```

To remove retained configurations and keys as well, use `sh /data/awg-native/uninstall.sh --purge`. Refresh the UniFi page afterward.

## Upstream

- [amneziawg-go](https://github.com/amnezia-vpn/amneziawg-go)
- [amneziawg-tools](https://github.com/amnezia-vpn/amneziawg-tools)
- [DjGreeZ/UniFi-AmneziaWG](https://github.com/DjGreeZ/UniFi-AmneziaWG)
