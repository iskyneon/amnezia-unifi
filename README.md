# Amnezia UniFi

![Amnezia UniFi panel](assets/panel.gif)

**Native AmneziaWG 3.1 VPN client integration for UniFi gateways.**

Manage up to four VPN connections, assign native UniFi routing policies, configure automatic failover, and monitor traffic statistics, availability history and recovery.

[![release](https://img.shields.io/github/v/release/iskyneon/amnezia-unifi?label=release&color=blue)](https://github.com/iskyneon/amnezia-unifi/releases/latest)
![protocol](https://img.shields.io/badge/AmneziaWG-3.1-blue)
![platform](https://img.shields.io/badge/platform-UniFi%20OS-informational)
![architecture](https://img.shields.io/badge/architecture-ARM64-informational)


---

## Contents

- [Features](#features)
- [Compatibility](#compatibility)
- [Quick start](#quick-start)
- [Management interface](#management-interface)
- [Failover and Health Check](#failover-and-health-check)
- [Policy-based routing](#policy-based-routing)
- [Architecture](#architecture)
- [Remote access](#remote-access)
- [Maintenance and recovery](#maintenance-and-recovery)
- [Troubleshooting](#troubleshooting)
- [Uninstall](#uninstall)
- [Building and testing](#building-and-testing)
- [Upstream](#upstream)

## Features

| Area | Capabilities |
| --- | --- |
| **UniFi integration** | Dedicated AmneziaWG Client section in the local VPN settings |
| **VPN connections** | Up to four active VPN clients; import native AWG 3.1 configurations |
| **Failover** | Independent tunnel checks, automatic backup selection, automatic or manual return to primary |
| **Health Check** | Configurable HTTPS endpoint and independent tunnel availability history |
| **Policy management** | Search, filter and bulk reassign native PBR rules; enable or disable rules and Kill Switch |
| **Traffic monitoring** | Public IP, live upload/download rates, monthly traffic and availability |
| **Events** | Connection, failover and recovery events |
| **Remote access** | Optional standalone HTTPS management panel with separate authentication |
| **Persistence** | Gateway-local configuration, UI asset backups and automatic recovery services |

## Compatibility

Tested reference combinations:

| Gateway | UniFi OS | Network |
| --- | --- | --- |
| UCG Ultra | 5.1.33 | 10.6.101 |
| UDR7 | 5.1.34 | 10.6.109 |
| UDM | 5.1.33 | 10.6.101 |
| UDM Pro | 5.1.34 | 10.6.109 |
| UDM Pro | 6.0.17 | 11.0.99 |
| UDM Pro | 6.0.19 | 11.1.61 |
| UDM Pro Max | 6.0.17 | 11.0.99 |

**Requirements:** ARM64 UniFi gateway, root shell access (SSH or built-in Debug Console), supported UniFi OS and Network assets, and an available VPN client slot.

> [!IMPORTANT]
> This is an independent experimental integration, not an official Ubiquiti product. Compatibility is checked against the installed UI assets. Back up the gateway before installing, retain SSH access and avoid unattended firmware or Network upgrades until verified.

## Quick start

### Install or upgrade

Choose either access method below. Both use the same installer and require a root shell on the gateway.

#### Option A — UniFi Debug Console (no separate SSH client)

1. Sign in to the local UniFi Network interface as an administrator.
2. Open **Settings → System → Advanced** and enable **Debug Tools**. On older Network versions, **Professional Installer** is also available in this area; enable it only if applicable to your installation. It is not a documented prerequisite for the Debug Console.
3. Apply the settings, then open **UniFi Devices** in the left navigation.
4. Select your **gateway / console** (e.g. UDM Pro or UCG Ultra), not an access point, switch or client device.
5. In the device's right-hand panel, select the **Settings** tab (gear icon), scroll down to **Manage**, and click **Debug**.
6. A terminal opens directly in the browser. Confirm that you are on the gateway and that `id -u` returns `0` (root). Run `bash` if you prefer a Bash shell, then execute the installation commands below, one line at a time.

**Network 11 note:** Ubiquiti removed the Professional Installer section in Network 11.0.97; it may therefore be absent on newer builds. Do not look for or enable unrelated Wi-Fi options to open the console. Debug Console requires a functioning UniFi Network interface; keep SSH available for recovery if the UI becomes unavailable.

References: [Ubiquiti — Connecting to UniFi with Debug Tools & SSH](https://help.ui.com/hc/en-us/articles/204909374-Connecting-to-UniFi-with-Debug-Tools-SSH) · [Network 11.0.97 release notes](https://community.ui.com/releases/UniFi-Network-Application-11-0-97/15662d06-8122-44e2-a1ba-af5d71b8a045).

#### Option B — SSH

Enable SSH under UniFi OS **Settings → Control Plane → Console → SSH**, then connect from your terminal:

```sh
ssh root@YOUR_GATEWAY_IP
```

#### Run the installer

In either root terminal, run:

```sh
curl -fsSL "https://raw.githubusercontent.com/iskyneon/amnezia-unifi/main/install.sh?nocache=$(date +%s)" -o /tmp/awg-install.sh
sh /tmp/awg-install.sh
```

The downloader selects the version-specific release installer and verifies its SHA-256 checksum. No compiler is required on the gateway. See [Releases](https://github.com/iskyneon/amnezia-unifi/releases) for published builds.

### Configure a connection

1. Export AmneziaWG client configuration with type **AmneziaWG Native Format** `.conf` file from your VPN server or provider.
2. Open the **local gateway address** in your browser and navigate to **Settings → VPN → AmneziaWG Client**.
3. Select **Add connection**, enter a name and import the configuration.
4. Assign the automatically created native WireGuard profile to UniFi routing policies and enable Kill Switch where appropriate.
5. Optionally add a second connection with its own client key and select it as the backup.

The four active-client limit includes other native UniFi VPN clients. Client DNS must be configured in UniFi; importing a VPN configuration does not configure LAN DNS. IPv6 tunneling is not supported.

## Management interface

| Section | Purpose |
| --- | --- |
| **Connections** | Create, edit and manage VPN profiles; view current status, public IP, traffic, speed, backup selection and Health Check history |
| **Policies** | View native routing rules, filter by interface and apply verified bulk changes |
| **Events** | Inspect connection and failover events |
| **Settings** | Configure the Health Check URL and optional remote access; view release information |

The product tour above uses illustrative data.

## Failover and Health Check

A backup connection provides an alternative tunnel for traffic assigned to the primary profile. Failover switches the actual exit inside the AWG routing namespace, without rewriting the native UniFi PBR assignments.

| Setting | Behavior |
| --- | --- |
| Check endpoint | Configurable HTTPS URL in Settings; default `https://1.1.1.1/cdn-cgi/trace` |
| Check interval | 10 seconds after the previous check completes |
| Failover threshold | Two consecutive failed checks |
| Automatic return | Three consecutive successful checks when enabled |
| No available exit | Traffic directed to the unavailable AWG ingress is blackholed |

Each enabled tunnel is checked independently, including while its traffic is routed through a backup. The check endpoint must be reachable through the tunnel.

**Blue Failover** identifies the active backup exit; Health Check history displays service availability, including blue Failover; hover to inspect independently measured primary tunnel health. Existing service history is retained. Service availability includes time served by the backup.

Failover runs on the gateway and does not require an open browser. Existing sessions may be interrupted when the public exit changes. A successful tunnel probe does not by itself prove end-to-end connectivity for every LAN client.

## Policy-based routing

Open **Settings → VPN → AmneziaWG Client → Policies**.

1. Search for rules or filter by their current interface.
2. Select individual rules or all visible rules.
3. Choose an action: **Reassign VPN**, **Enable**, **Disable**, **Enable Kill Switch** or **Disable Kill Switch**.
4. Select the destination VPN if required, then click **Review changes**.
5. Verify the proposed changes and select **Apply changes**.

The integration retains existing rule fields except for the selected change and verifies each update by reading it back. Successful batches clear their rollback journal and reload current assignments. Incomplete or unverified batches retain a browser-local recovery journal; restore or explicitly discard it before starting another batch.

> [!CAUTION]
> Bulk policy editing is experimental and not atomic. Test with a non-critical rule first. Disabling rules or Kill Switch can send traffic outside the VPN. Explicit next-hop rules and unsupported interface fields are protected; WAN destinations are not offered. Policy editing is available only in the local UniFi interface.

## Architecture

```mermaid
flowchart LR
    LAN[LAN clients] --> PBR[UniFi routing policies]
    PBR --> WG[Native WireGuard profile]
    WG --> Adapter[Local WG adapter]
    subgraph AWG[Isolated AWG namespace]
        Adapter --> Route[Exit selection]
        Route --> Primary[Primary AWG tunnel]
        Route -. Failover .-> Backup[Backup AWG tunnel]
    end
    Primary --> Internet[Internet]
    Backup --> Internet
    UI[UniFi Network panel] -. management .-> Service[AWG service]
    Service -. health checks and routing .-> Route
```

UniFi owns the native VPN profiles and routing policies. The integration manages the userspace AWG engine, local adapter, routing, health checks, statistics and failover. Configuration and operational data are stored on the gateway.

## Remote access

Optional standalone HTTPS access is disabled by default. Configure it under **Settings → Remote access** in the local UniFi interface.

- Separate panel password and configurable HTTPS port.
- Optional IP/subnet allowlist.
- Connection management, traffic statistics and events.
- Self-signed HTTPS certificate; verify its fingerprint before signing in.

A reachable address and port are required. Remote access does not expose bulk policy editing. Restrict access to trusted networks whenever possible.

## Maintenance and recovery

| Component | Location |
| --- | --- |
| Installation and configuration | `/data/awg-native/` |
| AWG binaries | `/data/awg-native/bin/` |
| Health Check configuration | `/data/awg-native/health-check.json` |
| Statistics database | `/data/awg-native/telemetry.sqlite` |
| VPN service | `awg-native.service` |
| Panel service | `awg-native-panel.service` |
| Recovery timer | `awg-native-recover.timer` |

Recovery services restore supported integration assets after disruption. Keep separate backups of gateway configuration and private VPN configuration files. Automatic recovery does not guarantee compatibility with new firmware builds.

## Troubleshooting

If the menu is missing, use the local console address rather than `unifi.ui.com`, refresh browser assets and check compatibility before reinstalling.

```sh
systemctl status awg-native.service awg-native-panel.service awg-native-recover.timer
journalctl -u awg-native.service -u awg-native-panel.service -u awg-native-recover.service -n 100 --no-pager
/data/awg-native/bin/awg --version
/data/awg-native/bin/amneziawg-go --version
```

If an installation reports an older version, download the installer directly from the desired release tag. Report the gateway model, UniFi OS version, Network version and integration release in [Issues](https://github.com/iskyneon/amnezia-unifi/issues). Redact private keys, credentials and sensitive configuration before sharing logs.

## Uninstall

Remove or reassign associated routing policies and VPN profiles first.

```sh
sh /data/awg-native/uninstall.sh
```

To also remove retained configurations and keys:

```sh
sh /data/awg-native/uninstall.sh --purge
```

Refresh the UniFi page afterward.

## Building and testing

The [release workflow](.github/workflows/release.yml) builds ARM64 engines from upstream sources, runs source and dataplane tests, packages the installer and publishes checksums with the release.

## Upstream

- [amneziawg-go](https://github.com/amnezia-vpn/amneziawg-go)
- [amneziawg-tools](https://github.com/amnezia-vpn/amneziawg-tools)
- [DjGreeZ/UniFi-AmneziaWG](https://github.com/DjGreeZ/UniFi-AmneziaWG)


### Existing connections during upgrades

Version 0.5.0 verifies saved client keys, actual UDAPI loopback endpoints, peer keys and internal addresses before installing. Existing slot numbers and Network IDs are retained. Native endpoints without local configurations are reserved, not overwritten. Conflicting identities stop the upgrade or are reported by the running service; no VPN profile or PBR rule is automatically deleted or rewritten. Missing configurations still require recovery from a trusted backup. A successful identity check does not guarantee upstream reachability.


### Optional Hiddify UniFi native panel

Since v0.5.1, the **same AmneziaWG UI adapter** can also host an optional
Hiddify Client module under UniFi Network → Settings → VPN. The module is
activated only if Hiddify UniFi has installed its own integrity-checked
`/data/hiddify-native/ui/native-panel.js` and matching manifest.

This keeps AmneziaWG and Hiddify as separate VPN products while preventing two
independent patchers from overwriting the same UniFi Network JavaScript bundles.
No Hiddify binary or subscription is installed by Amnezia UniFi. Reinstalling
Amnezia UniFi v0.5.1 after staging Hiddify's native module registers both
tabs; without Hiddify, AmneziaWG's layout is unchanged.
