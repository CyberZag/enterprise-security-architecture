Lab design, not production.

# Bill of materials

This is a bill of materials by role. The product names are examples of the class, so the design is not a single vendor's diagram. `lab_quantity` is what the linked lab builds today. `target_quantity` is this architecture. I do not own this list as hardware.

The warehouse stays a collapsed core: `core01` plus `sw-office`, `sw-floor`, and `sw-dock`. A distribution layer at that site would add a hop the lab does not have, and the distances do not need it. HQ has a core, a distribution pair, and an access switch per floor, because the data center and the IDFs are different rooms.

Out-of-band management is a switch, `oob-sw01`, for the hardware controllers, the UPS network cards, and the PDUs. It is not a VLAN on the office core. The SD-WAN role is the firewall pair itself: IPsec and BGP. I would add a separate SD-WAN edge only if I wanted the firewall to be a pure policy box. That is a later decision, recorded as an option in the table below.

Wireless at HQ is a controller and WPA3-Enterprise. The warehouse lab uses autonomous APs and writes WPA2-Enterprise against NPS, with a lab PSK until that test is done. I keep that as the lab state. The target is WPA3-Enterprise for laptops, and WPA3 for scanners when the handheld supports it. The evidence block is where I record what the handheld actually negotiates.

| ID | Role | Lab | Target | Class |
| --- | --- | --- | --- | --- |
| BOM-FW-HQ | HQ edge firewall, HA pair, NGFW with IPS | 0 | 2 | NGFW with IPS and HA. Examples: FortiGate, Palo Alto Networks, or a lab pair of pfSense or OPNsense |
| BOM-FW-WH | Warehouse edge firewall | 1 | 2 | The lab is one pfSense, `fw01`. The target is a pair after the transit renumber |
| BOM-FW-AZ | Azure hub firewall | 0 | 1 | Azure Firewall |
| BOM-CORE-HQ | HQ office core | 0 | 2 | Layer 3 stack or MLAG pair. Examples: Cisco Catalyst, Juniper, Arista |
| BOM-CORE-DC | Data center core | 0 | 2 | Layer 3 pair for the server VLANs |
| BOM-CORE-WH | Warehouse collapsed core | 1 | 1 | `core01`, as in the lab |
| BOM-DIST-HQ | HQ distribution | 0 | 2 | Between the data center and the floor IDFs |
| BOM-ACC-HQ | HQ access, PoE, 802.1X | 0 | 2 | One switch per office floor |
| BOM-ACC-WH | Warehouse access | 3 | 3 | `sw-office`, `sw-floor`, `sw-dock` |
| BOM-OOB | Out-of-band switch | 0 | 1 | Small managed switch for iLO, iDRAC, CIMC, UPS, and PDU |
| BOM-SDWAN | Site edge routing | 0 | 2 | The firewall pair. A separate SD-WAN box is optional |
| BOM-WLC | Wireless controller | 0 | 1 | HQ. Examples: Cisco, Aruba, or a cloud controller |
| BOM-AP-HQ | HQ access points | 0 | 2 | Wi-Fi 6 or 6E, WPA3-Enterprise |
| BOM-AP-WH | Warehouse access points | 4 | 4 | The four APs in the lab |
| BOM-PRINT | Office printers | 1 | 3 | Printer VLAN, IPP |
| BOM-LABEL | Label printers | 2 | 2 | TCP 9100, as the lab specifies |
| BOM-CAM | Cameras | 3 | 8 | PoE fixed cameras, no internet path |
| BOM-NVR | Recorders | 1 | 2 | `nvr01` and `nvr-hq01` |
| BOM-BADGE | Readers and door controllers | 0 | 6 | 13.56 MHz class readers. Examples: HID |
| BOM-ACS | Access control server | 0 | 1 | Separate from Active Directory. Examples: Genetec, LenelS2, Gallagher |
| BOM-HV | Hypervisor hosts | 0 | 3 | Three nodes. Examples: Hyper-V, Proxmox VE, vSphere |
| BOM-STOR | Shared storage | 0 | 1 | Dual-controller array on the storage VLAN |
| BOM-DC | Domain controllers | 1 | 2 | Windows Server. `dc01` at TOR, `dc02` in the data center |
| BOM-FILE | File servers | 1 | 2 | `file01` and `file-hq01` |
| BOM-APP | Application server | 0 | 1 | `app01` |
| BOM-SQL | Database | 0 | 1 | SQL Server with TDE, or the engine I install and record |
| BOM-BAK | Backup servers | 0 | 2 | `bak01` and `bak-tor`. Examples: Veeam, Commvault, or a lab-class copy with object lock |
| BOM-LOG | Collectors | 1 | 2 | `log01` and `log-hq01` |
| BOM-PROXY | Explicit proxy | 0 | 1 | TCP 8080 on `proxy01`, for servers |
| BOM-PKI | Issuing CA | 0 | 1 | AD CS. The root stays offline |
| BOM-PAW | Privileged access workstations | 0 | 2 | Dedicated Windows 11 desktops |
| BOM-JUMP | Tier-1 jump host | 0 | 1 | RDP to member servers, not to domain controllers |
| BOM-UPS | UPS | 0 | 4 | Data center pair, plus closet units. Network card on OOB |
| BOM-PDU | Metered PDU | 0 | 4 | Management interface on OOB |
| BOM-ENV | Room sensors | 0 | 2 | Temperature, and a leak sensor if cooling is installed |
| BOM-PHONE | Desk phones | 0 | 12 | PoE, voice VLAN |
| BOM-SCAN | Handheld scanners | 1 | 8 | Scanner SSID |
| BOM-PBX | Phone systems | 1 | 2 | `pbx01` in the lab, `pbx-hq01` on the HQ voice VLAN |

## Servers the target runs

| Name | Role | VLAN |
| --- | --- | --- |
| `dc01`, `dc02` | Directory, DNS, DHCP failover pair at HQ | Identity |
| `dc01` | TOR directory, DNS, and DHCP at `10.20.20.10` | Warehouse servers |
| `aadconnect01` | Entra Connect. Not a domain controller | Identity |
| `file-hq01`, `file01` | Files. `file01` also hosts the scanner app | Files, warehouse servers |
| `app01` | Line-of-business app | App |
| `sql01` | Database | Data |
| `log-hq01`, `log01` | Collectors | Logging, warehouse servers |
| `proxy01` | Server patch proxy | Logging |
| `bak01`, `bak-tor` | Backup | Backup, warehouse servers |
| `pki01` | Issuing CA | PKI |
| `acs01`, `nvr-hq01`, `nvr01` | Physical security | Physical security, warehouse servers |
| `paw01`, `paw02`, `jump01` | Administration | PAW |

The Active Directory lab builds one DC and one client. The warehouse lab places `dc01`, `file01`, `log01`, `nvr01`, and `pbx01` on VLAN 20. Those placements stay. New HQ servers are the rows that the labs do not have yet.

## Evidence

```text
[serial numbers and firmware, when I buy or borrow gear]
```
