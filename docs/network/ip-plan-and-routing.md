Lab design, not production.

# IP plan and routing

Addresses are private [RFC 1918](https://www.rfc-editor.org/info/rfc1918) ranges, plus documentation addresses from [RFC 5737](https://www.rfc-editor.org/info/rfc5737) where a diagram needs a public-side label.

The warehouse site is TOR. Its prefix is `10.20.0.0/16`. VLAN N is `10.20.N.0/24`, mask `255.255.255.0`. `dc01` is `10.20.20.10`. That is the warehouse network lab, unchanged. The repo for that lab is [small-office-network-lab](https://github.com/CyberZag/small-office-network-lab), which is being renamed warehouse-network-lab.

The data center is `10.30.0.0/16`. VLAN N there is `10.30.N.0/24`. `dc02` is `10.30.20.11` on VLAN 20. It is not named `dc01`, and it does not use `10.20.20.10`.

The head office user network is `10.10.0.0/16`, with the same rule: VLAN N is `10.10.N.0/24`. Transit links and Azure subnets are not those VLANs.

The machine-readable plan is [catalog/ip-plan.yaml](../../catalog/ip-plan.yaml).

## Naming map

| Architecture | Lab | Address | Role |
| --- | --- | --- | --- |
| `dc01` | `dc01` | `10.20.20.10` | TOR domain controller, PDC emulator, VLAN 20 |
| `dc02` | none | `10.30.20.11` | Second domain controller, data center VLAN 20 |
| `fw01` | `fw01` | `10.20.1.1` and lab WAN `172.16.1.2` | Warehouse edge. One node in the lab |
| `file01` | `file01` | `10.20.20.11` | Warehouse files and the scanner app |
| `log01` | `log01` | `10.20.20.12` | Warehouse collector |
| `nvr01` | `nvr01` | `10.20.20.13` | Warehouse recorder |
| `pbx01` | `pbx01` | `10.20.20.14` | Warehouse PBX |
| `core01` | `core01` | `10.20.1.2` and `10.20.10.1` | Warehouse core |
| `admin01` | `admin01` | `10.20.30.10` | The only office host that may SSH to warehouse switches in the lab |

DHCP for the warehouse client VLANs comes from the site DC. The core relays. Ranges start at `.50` so `.1` through `.49` stay free for gateways and static hosts. Guest DNS is `1.1.1.1` and `1.0.0.1`. Internal forwarders in the lab are `1.1.1.1` and `9.9.9.9`. The target moves internal forwarders to a filtering resolver and leaves guest DNS public. I do not point guest scopes at `corp.contoso.local`.

## Warehouse prefixes I will not renumber

These match the lab, including the transit `/30` and the simulated ISP `172.16.1.0/24` whose gateway is `172.16.1.1`.

| VLAN | Name | Prefix | Gateway |
| --- | --- | --- | --- |
| | WH-TRANSIT | `10.20.1.0/30` | `10.20.1.1` |
| 10 | MGMT | `10.20.10.0/24` | `10.20.10.1` |
| 20 | SERVERS | `10.20.20.0/24` | `10.20.20.1` |
| 30 | OFFICE | `10.20.30.0/24` | `10.20.30.1` |
| 40 | SCANNERS | `10.20.40.0/24` | `10.20.40.1` |
| 50 | CORP-WIFI | `10.20.50.0/24` | `10.20.50.1` |
| 60 | GUEST | `10.20.60.0/24` | `10.20.60.1` |
| 70 | CCTV | `10.20.70.0/24` | `10.20.70.1` |
| 80 | PRINTERS | `10.20.80.0/24` | `10.20.80.1` |
| 90 | VOIP | `10.20.90.0/24` | `10.20.90.1` |
| 100 | DMZ | `10.20.100.0/24` | `10.20.100.1` on `fw01` |
| 110 | TOR-BADGE | `10.20.110.0/24` | `10.20.110.1` |

VLAN 110 is the addition. It is not in the lab trunk list. The lab VPN pool `10.200.0.0/24` stays the IT VPN pool. Staff remote access uses `10.210.0.0/24` for ZTNA so the two pools do not share a policy.

An HA pair at the warehouse needs more than two addresses on the transit link. The `/30` cannot hold them. I do not allocate a second prefix on top of the lab `/30`. Widening that link is a phase task, done when the second firewall exists, and the validation plan has a line for it.

## HQ and the data center

The office core and the data center core each have their own transit to the HQ firewall pair. The pair's virtual addresses are `10.10.1.1` toward the office and `10.30.1.1` toward the data center. Node addresses are `.3` and `.4` on each `/29`. The cores use `.2`.

Public-side labels, which are documentation addresses and not a provider assignment:

| Label | Address |
| --- | --- |
| HQ ISP A | `203.0.113.10` |
| HQ ISP B | `203.0.113.11` |
| Warehouse provider side | `203.0.113.20` |
| Azure VPN gateway, diagram label | `203.0.113.50` |

The parent range is `203.0.113.0/24`. The lab WAN stays `172.16.1.0/24` inside the simulator. Both can be true: one is the bench, one is the label on the architecture drawing.

## Azure

| Subnet | Prefix | Why the name matters |
| --- | --- | --- |
| GatewaySubnet | `10.40.0.0/27` | Azure requires this name for the VPN gateway |
| AzureFirewallSubnet | `10.40.1.0/26` | Azure requires this name and at least a `/26` |
| AzureBastionSubnet | `10.40.2.0/26` | Azure requires this name |
| snet-dns | `10.40.11.0/24` | Private DNS resolver inbound |
| snet-mgmt | `10.40.12.0/24` | Hub management, empty until I place a host |
| snet-app | `10.50.1.0/24` | Spoke applications |
| snet-data | `10.50.2.0/24` | Spoke data, private |
| snet-pe | `10.50.3.0/24` | Private endpoints, including backup storage |

`10.51.0.0/24` is reserved for a domain controller in Azure and is not built. `10.60.0.0/16` is reserved for Ottawa and is not built. Tunnel addresses are `10.255.1.0/30` between HQ and the warehouse and `10.255.2.0/30` between HQ and Azure.

Design labels, not addresses Azure has assigned me: Azure Firewall `10.40.1.4`, Bastion `10.40.2.4`, DNS resolver inbound `10.40.11.4`. The evidence block is where a real deployment address would go.

## Full prefix list

| Prefix | Site | Name | Status |
| --- | --- | --- | --- |
| `10.10.1.0/29` | hq | HQ-TRANSIT-OFFICE | allocated |
| `10.10.10.0/24` | hq | HQ-MGMT | allocated |
| `10.10.30.0/24` | hq | HQ-OFFICE | allocated |
| `10.10.31.0/24` | hq | HQ-FINANCE | allocated |
| `10.10.50.0/24` | hq | HQ-WIFI | allocated |
| `10.10.60.0/24` | hq | HQ-GUEST | allocated |
| `10.10.70.0/24` | hq | HQ-CCTV | allocated |
| `10.10.80.0/24` | hq | HQ-PRINT | allocated |
| `10.10.90.0/24` | hq | HQ-VOICE | allocated |
| `10.10.100.0/24` | hq | HQ-DMZ | allocated |
| `10.10.110.0/24` | hq | HQ-BADGE | allocated |
| `10.20.1.0/30` | tor | WH-TRANSIT | allocated |
| `10.20.10.0/24` | tor | MGMT | allocated |
| `10.20.20.0/24` | tor | SERVERS | allocated |
| `10.20.30.0/24` | tor | OFFICE | allocated |
| `10.20.40.0/24` | tor | SCANNERS | allocated |
| `10.20.50.0/24` | tor | CORP-WIFI | allocated |
| `10.20.60.0/24` | tor | GUEST | allocated |
| `10.20.70.0/24` | tor | CCTV | allocated |
| `10.20.80.0/24` | tor | PRINTERS | allocated |
| `10.20.90.0/24` | tor | VOIP | allocated |
| `10.20.100.0/24` | tor | DMZ | allocated |
| `10.20.110.0/24` | tor | TOR-BADGE | allocated |
| `10.30.1.0/29` | dc-tor | DC-TRANSIT | allocated |
| `10.30.10.0/24` | dc-tor | HV-MGMT | allocated |
| `10.30.11.0/24` | dc-tor | OOB | allocated |
| `10.30.12.0/24` | dc-tor | PAW | allocated |
| `10.30.20.0/24` | dc-tor | IDENTITY | allocated |
| `10.30.21.0/24` | dc-tor | FILES | allocated |
| `10.30.22.0/24` | dc-tor | APP | allocated |
| `10.30.23.0/24` | dc-tor | DATA | allocated |
| `10.30.24.0/24` | dc-tor | LOGGING | allocated |
| `10.30.25.0/24` | dc-tor | BACKUP | allocated |
| `10.30.26.0/24` | dc-tor | PKI | allocated |
| `10.30.27.0/24` | dc-tor | PHYSSEC | allocated |
| `10.30.28.0/24` | dc-tor | STORAGE | allocated |
| `10.40.0.0/27` | azure-hub | GatewaySubnet | allocated |
| `10.40.1.0/26` | azure-hub | AzureFirewallSubnet | allocated |
| `10.40.2.0/26` | azure-hub | AzureBastionSubnet | allocated |
| `10.40.11.0/24` | azure-hub | snet-dns | allocated |
| `10.40.12.0/24` | azure-hub | snet-mgmt | allocated |
| `10.50.1.0/24` | azure-spoke | snet-app | allocated |
| `10.50.2.0/24` | azure-spoke | snet-data | allocated |
| `10.50.3.0/24` | azure-spoke | snet-pe | allocated |
| `10.51.0.0/24` | azure-spoke | RESERVED-AZURE-DC | reserved |
| `10.60.0.0/16` | ott | RESERVED-OTT | reserved |
| `10.200.0.0/24` | remote | VPN | allocated |
| `10.210.0.0/24` | remote | ZTNA | allocated |
| `10.255.1.0/30` | wan | TUN-HQ-WH | allocated |
| `10.255.2.0/30` | wan | TUN-HQ-AZURE | allocated |
| `172.16.1.0/24` | tor-lab | LAB-ISP | allocated |
| `203.0.113.0/24` | documentation | TEST-NET-3 | documentation |

VLAN 999 is the native and parking VLAN at both buildings. It has no SVI and no prefix in the table.

## Routing

Inside a site, the core is the gateway. The core's default route is the local firewall. The core does not NAT. The firewall NATs the site summary to the WAN address, which is the same lesson as the warehouse lab: automatic NAT on the firewall only covers the transit subnet, so the site summary is a manual outbound NAT rule, and the firewall has a route back to the site summary through the core.

Between sites, the firewalls speak BGP. HQ originates `10.10.0.0/16` and `10.30.0.0/16`. The warehouse originates `10.20.0.0/16`. Prefix lists then drop what must not be reachable: OOB `10.30.11.0/24`, storage `10.30.28.0/24`, the PAW VLAN `10.30.12.0/24`, guest, cameras, scanners, and badge. The firewall policy is the second control, so a leaked route is still denied.

Azure uses the hub. Spokes send on-premises prefixes and their default to Azure Firewall. The warehouse does not have its own Azure tunnel. If HQ is down, the warehouse keeps local DNS and the scanner app's local read path, and it loses the SQL write path and the cloud. That residual is R-14 and R-19.

Private ASNs in the plan: HQ `65010`, warehouse `65020`, Azure VPN gateway `65515`. I record the values Azure actually shows in the evidence block.

NTP follows the directory. `dc01` at `10.20.20.10` is the PDC emulator and syncs to an external NTP source. `dc02` syncs to `dc01`. Network gear at TOR syncs to `dc01`. Gear in the data center syncs to `dc02` or to `dc01` if `dc02` is down. Time zone on the network gear is UTC, as in the warehouse lab, so the firewall, the switches, and the collector line up.

TOR is `10.20.0.0/16`. Where a VLAN number is used, VLAN N is `10.20.N.0/24`. The data center is `10.30.0.0/16`, and VLAN N there is `10.30.N.0/24`. The head-office user prefixes follow the same rule on `10.10.0.0/16`. Transit links and Azure subnets are not VLANs, so they do not use that octet.

## Evidence

```text
[show ip route or the lab equivalent]
[Azure effective routes, when a tenant exists]
```
