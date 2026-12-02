Lab design, not production.

# Segmentation, NAC, the DMZ, and remote access

A VLAN is a broadcast boundary. The control is the rule that decides which of those networks may start a conversation. That sentence is the warehouse lab's, and it is the rule I kept while adding the head office and the data center.

## Segmentation

| Zone | May start a session to | Notes |
| --- | --- | --- |
| HQ office | Identity, HQ files, the app on HTTPS, printers, the internet | Not SQL, not the PAW VLAN, not OOB |
| Finance | Identity, the finance share, the app, the payment provider | A separate VLAN from the general office |
| HQ Wi-Fi | The same staff resources as the office | Not the finance VLAN and not switch management |
| Warehouse office | The site DC, `file01`, printers, `portal01`, the internet | `admin01` may SSH to switch management |
| Warehouse Wi-Fi | The site DC, `file01`, printers, the internet | Not the wired office VLAN |
| Scanners | DNS, `file01` TCP 443, label printers TCP 9100 | No internet |
| Guest, both sites | Public DNS and the internet | No RFC 1918 |
| Cameras | The recorder and NTP | No internet |
| Badge | `acs01` | No internet |
| Printers and phones | The reply path, the PBX, NTP | Not general clients |
| App | SQL on TCP 1433, identity | The only SQL client besides `file01` |
| DMZ | The internet | Does not initiate into the data center |
| PAW | Identity, OOB, Bastion, and switch management in the target | Daily PCs do not reach this VLAN |
| Storage | The hypervisors and the array | No route |
| Azure spokes | What the NSG and Azure Firewall allow | Default deny |

East-west inside a server VLAN is the host firewall and the hypervisor port group. The Active Directory lab already sets the domain firewall profile to block inbound by default. I keep that GPO and add the server-to-server exceptions by group, not by "any member server."

Microsegmentation in Azure is the NSG on each spoke subnet plus Azure Firewall for anything that crosses the hub. Private endpoints for storage mean the backup path does not use a public blob address.

## 802.1X and NAC

The warehouse lab leaves NPS and `aaa new-model` out of the base paste, because a bad cutover locks the switches. I agree with that. The target is still 802.1X, in this order:

1. The issuing CA is online and a test workstation has a certificate.
2. NPS on `dc01` answers RADIUS on UDP 1812 and UDP 1813 for TOR. `dc02` is the second server when the data center is up. A WAN failure does not stop floor authentication, because `dc01` is on the warehouse VLAN.
3. One spare access port succeeds, with the console session still open.
4. Corporate laptops use EAP-TLS. The interim, if I have to demonstrate RADIUS before the CA exists, is PEAP, and I record it as interim.
5. Scanners use the same RADIUS server when the handheld supports it. Until then they stay on the scanner SSID with the lab's separate VLAN and ACL, which is already a control.
6. Guest does not use 802.1X. Guest uses a captive portal, client isolation, and the guest ACL.
7. Printers, cameras, badge controllers, and APs use MAC Authentication Bypass only where 802.1X is impossible, and the MAC bypass group is an allow-list I review. A MAC is not a secret.

Failed authentication lands on VLAN 999, which has no gateway, or the port stays unauthorized. I do not fail open into the office VLAN.

Wireless:

| SSID | VLAN | Auth |
| --- | --- | --- |
| CORP-HQ | 50 | WPA3-Enterprise, EAP-TLS |
| GUEST-HQ | 60 | Captive portal, isolation, public DNS |
| WH-CORP | 50 | WPA3-Enterprise where the client can. The lab write-up is WPA2-Enterprise against NPS |
| WH-SCAN | 40 | Enterprise auth when the handheld can do it |
| WH-GUEST | 60 | Isolation, public DNS, the lab's guest pattern |

AP management is VLAN 10, tagged. The AP trunk native VLAN is 999. An AP port does not get port security. An AP bridges every client MAC.

## DMZ

Both DMZs hang off the firewall, not off the core. `portal01` at `10.20.100.10` is the lab's optional vendor-style page. It is not the payment form. The payment form is the provider's page on the internet. The HQ DMZ `10.10.100.0/24` is where a reverse proxy would sit if I publish a name. Inbound from the internet to that proxy is a rule I add when there is a name to publish. Until then, inbound is deny, plus IPsec.

A DMZ host may patch outbound. It may not open a session to `10.0.0.0/8`.

## VPN and ZTNA

| Pool | Who | What they can open |
| --- | --- | --- |
| `10.200.0.0/24` | IT, and the lab's current VPN users | The lab allows servers, the office VLAN, and printers. The target narrows this pool to IT and retires the wide rule |
| `10.210.0.0/24` | Staff, through ZTNA | `file-hq01` SMB and `app01` HTTPS. Not identity, not switch management, not scanners |

The lab terminates OpenVPN on UDP 1194 and uses split tunnel so a home PC keeps its own internet path. I keep that as the lab. The HQ firewalls do not listen on UDP 1194. Site-to-site is IPsec, UDP 500 and UDP 4500, plus ESP. Staff remote access is ZTNA to a published application, with the device and the user both checked. A full-tunnel VPN into the office VLAN is the pattern I am moving away from, and I will not call the lab VPN a ZTNA product.

Vendor access is a ZTNA app to one named host, opened with a ticket and removed when the ticket closes. A vendor appliance that brings its own outbound tunnel is reviewed before it is racked. That is R-08.

## East-west controls, listed once

| Control | Where it sits |
| --- | --- |
| Core ACL, default deny | `core01`, `core-hq`, `core-dc` |
| Stateful policy | The firewalls, including the second copy of guest, scanner, and camera isolation |
| Prefix lists on BGP | HQ and warehouse firewalls, and the Azure gateway |
| Host firewall GPO | Domain members |
| Hypervisor port groups | One server VLAN per port group. The office trunk does not carry them |
| NSG and Azure Firewall | The hub and the spokes |
| No route | Storage, and OOB except the firewall interface the PAW uses |

I do not copy the entire matrix onto every device. Two full copies drift. The warehouse lab makes that point, and the policy file keeps `phase: lab` and `phase: target` so I can see which rule I can demonstrate today.

## Evidence

```text
[802.1X success on one spare port]
[guest client cannot reach 10.20.20.10]
```
