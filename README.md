# amnezia-unifi

AmneziaWG 3.1 integration with the native UniFi VPN interface. Create up to four connections, assign UniFi routing policies, configure failover and view traffic statistics, availability history and events.

[Project website](https://iskyneon.github.io/amnezia-unifi/) · [Installation](https://iskyneon.github.io/amnezia-unifi/installation/) · [Architecture](https://iskyneon.github.io/amnezia-unifi/architecture/) · [Releases](https://github.com/iskyneon/amnezia-unifi/releases)

> Integration version: **0.3.6**. Requires a native AmneziaWG **3.1** .conf file. The protocol and integration versions are separate.

A native local WireGuard profile is automatically created when an AWG configuration is imported. Select this profile in UniFi routing policies. Failover does not require changing policies.

This independent experimental integration is not affiliated with Ubiquiti. Installation modifies UniFi files. Back up your gateway and retain root SSH access.

## Compatibility

| Device | UniFi OS | UniFi Network |
| --- | --- | --- |
| UDR7 | 5.1.34+ | 10.6.109+ |
| UDM | 5.1.33+ | 10.6.101+ |
| UDM Pro | 5.1.34+ | 10.6.109+ |
| UDM / UDM Pro Max | 6.0.17 | 11.0.99 |
| UCG Ultra | 5.1.33 | 10.6.101 (installation tested; cloud menu unavailable) |

Minimum: ARM64, UniFi OS 5.1.33 and Network 10.6.101. Network 10 and 11 interface structures are checked during installation. Newer versions are not guaranteed compatible. Automatic OS and Network updates have not been tested; disable them before installation.

## Installation

Run as root over SSH on the gateway:

```sh
curl -fsSL https://raw.githubusercontent.com/iskyneon/amnezia-unifi/main/install.sh -o /tmp/awg-install.sh && sh /tmp/awg-install.sh
```

Engines, panel and recovery services are installed in `/data/awg-native`. Original interface files are backed up. No on-device compilation is required.

To upgrade from 0.3.x, repeat installation; connections, keys and settings are retained. For 0.2.x, save original configurations, remove the old integration using `uninstall.sh --purge` and remove associated UniFi profiles and policies before reinstalling.

## Usage

1. Open UniFi using the gateway's local IP. The custom menu is not displayed through unifi.ui.com.
2. Open **Settings → VPN → AmneziaWG Client**, select **Add connection** and upload an AWG 3.1 configuration.
3. Select the new VPN profile in UniFi routing policies and enable Kill Switch.
4. Optionally add a second connection and select it as the primary connection's backup.

The settings gear provides optional remote panel access with a separate password and an IP/subnet allowlist. It is disabled by default and uses a self-signed HTTPS certificate. A reachable address and port are required.

Configure client DNS in UniFi. The AWG file does not configure LAN DNS. Connectivity checks require 1.1.1.1 in AllowedIPs. IPv6 tunneling is unsupported.

## Uninstallation

Remove or reassign associated UniFi policies and VPN profiles first. Run as root:

```sh
sh /data/awg-native/uninstall.sh
```

Configurations and keys are retained. To remove them too:

```sh
sh /data/awg-native/uninstall.sh --purge
```

Refresh the UniFi page afterward.

## Build

Run `python3 src/build.py` from the repository root. Packages are written to `src/dist/`. Source code and bundled engine licenses are under `src/`. Release archives are available in GitHub Releases. Original integration attribution is retained in CITATION.cff.
