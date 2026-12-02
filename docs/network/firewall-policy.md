Lab design, not production.

# Firewall policy

Default is deny. A row is who may start a flow. On the warehouse core the ACLs are stateless, so a printer reply is its own permit, matching the lab. On the firewalls the policy is stateful, so the reply rides the session. I do not put `permit tcp any any established` on an SVI and call it stateful.

The catalog is [catalog/firewall-policy.yaml](../../catalog/firewall-policy.yaml). `phase: lab` is what the warehouse lab builds. `phase: target` is this architecture. `phase: both` is the same decision in either reading. Rule order on a device is the order that makes the more specific deny win: guest to RFC 1918 before guest to the internet, scanners' three permits before the scanner deny-all, the PAW-to-OOB permit before the any-to-OOB deny.

## Services named in the rules

| Service | Ports | Where I am specific |
| --- | --- | --- |
| dns | UDP/TCP 53 | Clients to a DC, or guest to `1.1.1.1` and `1.0.0.1` |
| web | TCP 80 and TCP 443 | User browsing and SaaS |
| https | TCP 443 | A named host |
| identity | DNS, Kerberos 88, LDAP 389, LDAPS 636, SMB 445, Kerberos password change 464 | Clients to a DC. I do not open the whole server VLAN |
| smb | TCP 445 | SMB3. SMB1 stays disabled |
| print | TCP 9100 and IPP TCP 631 | Office printing. LPD TCP 515 stays off |
| raw-print | TCP 9100 | Label printers, as the lab specifies |
| print-reply | the return of those print ports | Stateless core ACLs only |
| ntp | UDP 123 | To the local DC or to `dc01` |
| camera-ingest | TCP 443 and TCP 554 | The recorder. A different camera OS gets its port added from the vendor document, in this file, when I choose the camera |
| ssh | TCP 22 | Network gear, from `admin01` or the PAW |
| voice | SIP and RTP to the PBX only | The PBX ports are recorded when the PBX is installed. They are not opened to the internet |
| mgmt-support | syslog, NTP, DNS, RADIUS UDP 1812 and 1813 | Switches to the DC and the collector |
| openvpn | UDP 1194 | `fw01` in the lab only |
| ipsec | UDP 500, UDP 4500, ESP | HQ site-to-site |
| sql | TCP 1433 | `app01` and `file01` to `sql01` |
| proxy | TCP 8080 | Servers to `proxy01`. I chose 8080 for the design |
| syslog-tls | TCP 6514 | Collectors |
| admin-remote | TCP 3389 and TCP 5986 | PAW and jump host. WinRM HTTP 5985 is off |
| oob-admin | TCP 443 and TCP 22 | PAW to hardware controllers |
| ad-replication | DNS, Kerberos, LDAP, LDAPS, SMB, RPC endpoint mapper TCP 135, DFSR TCP 5722, global catalog TCP 3268 and 3269 | Between DCs. I set NTDS replication to a static RPC port and record the number I configured |
| backup-agent | the vendor port, recorded at install | `bak-tor` to `bak01` |
| badge | the controller's port, recorded at install | Readers to `acs01` |
| pki-client | TCP 80 for the CRL and TCP 443 for enrollment | To `pki01` only |
| rdp | TCP 3389 | Denied from the internet in ZT-005 |
| staff-apps | the lab VPN's current reach: servers, office, printers | Lab phase only |

## Evaluation notes

TOR-016 permits `admin01` to SSH, and TOR-018 denies the rest of the office VLAN to management. On a stateless ACL the host permit has to be above the subnet deny. HQ-021 permits the PAW to OOB, and HQ-027 denies everyone else. Same ordering.

TOR-030 is the lab's direct internet path for the server VLAN. TOR-031 is the target, through `proxy01`. I do not turn off TOR-030 in the lab write-up until the proxy is in the path and a server can still patch. That test is in the validation plan.

TOR-037 is the lab VPN. The target staff path is ZT-001 and ZT-002. I leave the lab rule in place so the warehouse document and this one do not disagree.

HQ-028 is the only SQL permit from the app tier. SITE-002 is the only SQL permit from the warehouse, and the source is `file01`.

## Rule table

| ID | Phase | Site | Source | Destination | Service | Action | Why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TOR-001 | both | tor | warehouse-guest | rfc1918 | any | deny | Guest Wi-Fi reaches the internet and its own gateway. |
| TOR-002 | both | tor | warehouse-guest | public-dns | dns | allow | Guest scopes use 1.1.1.1 and 1.0.0.1, and they do not use the domain controllers. |
| TOR-003 | both | tor | warehouse-guest | internet | web | allow | Visitors can browse. TOR-001 is above this permit. |
| TOR-004 | both | tor | scanners | dc01 | dns | allow | Handhelds resolve the scanner app by name. |
| TOR-005 | both | tor | scanners | file01 | https | allow | The scanner app is HTTPS on file01. |
| TOR-006 | both | tor | scanners | label-printers | raw-print | allow | The lab prints labels on TCP 9100. |
| TOR-007 | both | tor | scanners | any | any | deny | A scanner is not a general client and has no internet path. |
| TOR-008 | both | tor | warehouse-cameras | nvr01 | camera-ingest | allow | Footage goes to the recorder. |
| TOR-009 | both | tor | warehouse-cameras | dc01 | ntp | allow | Cameras take time from the site DC. |
| TOR-010 | both | tor | warehouse-cameras | any | any | deny | Cameras have no internet permit. |
| TOR-011 | both | tor | warehouse-office | dc01 | identity | allow | Dock and office PCs authenticate to the site DC. |
| TOR-012 | both | tor | warehouse-office | file01 | smb | allow | The office and warehouse shares are on file01. |
| TOR-013 | both | tor | warehouse-office | warehouse-printers | print | allow | Staff print. Scanners use the narrower raw-print rule. |
| TOR-014 | both | tor | warehouse-office | portal01 | https | allow | The optional DMZ portal is HTTPS only. |
| TOR-015 | both | tor | warehouse-office | internet | web | allow | Office and dock PCs browse. DNS stays on the site DC. |
| TOR-016 | both | tor | admin01 | warehouse-mgmt | ssh | allow | The lab allows SSH from 10.20.30.10 only. |
| TOR-017 | target | tor | paw | warehouse-mgmt | ssh | allow | After the PAW path is tested, switch administration moves to the PAW subnet. |
| TOR-018 | both | tor | warehouse-office | warehouse-mgmt | any | deny | The rest of the office VLAN is not the network team. admin01 is the host exception in TOR-016. |
| TOR-019 | both | tor | warehouse-wifi | dc01 | identity | allow | Corporate laptops authenticate. They are a separate VLAN from the office. |
| TOR-020 | both | tor | warehouse-wifi | file01 | smb | allow | Staff on Wi-Fi use the same file server. |
| TOR-021 | both | tor | warehouse-wifi | warehouse-printers | print | allow | Staff on Wi-Fi can print. |
| TOR-022 | both | tor | warehouse-wifi | warehouse-office | any | deny | Wi-Fi does not start sessions into the wired office VLAN. |
| TOR-023 | both | tor | warehouse-wifi | warehouse-mgmt | any | deny | Wireless clients do not administer switches. |
| TOR-024 | both | tor | warehouse-printers | warehouse-office | print-reply | allow | The core ACLs are stateless. Printer replies are an explicit permit. |
| TOR-025 | both | tor | warehouse-printers | warehouse-wifi | print-reply | allow | The same stateless return path for corporate Wi-Fi. |
| TOR-026 | both | tor | warehouse-printers | any | any | deny | Printers do not browse and do not open sessions to servers. |
| TOR-027 | both | tor | warehouse-voice | pbx01 | voice | allow | Phones register to the site PBX. |
| TOR-028 | both | tor | warehouse-voice | dc01 | ntp | allow | Phones take time from the site DC. |
| TOR-029 | both | tor | warehouse-voice | any | any | deny | A phone is not a workstation. |
| TOR-030 | lab | tor | warehouse-servers | internet | web | allow | The lab lets the server VLAN patch and resolve external names directly. |
| TOR-031 | target | tor | warehouse-servers | proxy01 | proxy | allow | The target sends server patch traffic through the explicit proxy. |
| TOR-032 | both | tor | warehouse-mgmt | dc01 | mgmt-support | allow | Switches send syslog, NTP, DNS, and RADIUS to the site DC and the collector. |
| TOR-033 | both | tor | warehouse-dmz | internet | web | allow | The optional portal can fetch updates. |
| TOR-034 | both | tor | warehouse-dmz | rfc1918 | any | deny | The portal does not open a session to the DC or the file server. |
| TOR-035 | both | tor | internet | warehouse-firewall | any | deny | The WAN side does not publish the firewall UI or RDP. |
| TOR-036 | lab | tor | internet | fw01 | openvpn | allow | The lab terminates OpenVPN on UDP 1194. |
| TOR-037 | lab | tor | vpn | warehouse-servers | staff-apps | allow | The lab VPN may reach servers, the office VLAN, and printers. |
| TOR-038 | both | tor | vpn | warehouse-guest | any | deny | Remote access is not a path onto guest Wi-Fi. |
| TOR-039 | both | tor | vpn | scanners | any | deny | Remote access is not a path onto the floor scanners. |
| TOR-040 | both | tor | vpn | warehouse-cameras | any | deny | Remote access is not a path onto the cameras. |
| TOR-041 | both | tor | vpn | warehouse-mgmt | any | deny | The VPN pool is not the switch management plane. |
| TOR-042 | target | tor | warehouse-badge | acs01 | badge | allow | Door controllers report to the access-control server. |
| TOR-043 | target | tor | warehouse-badge | any | any | deny | Badge gear has no internet path. |
| HQ-001 | target | hq | hq-guest | rfc1918 | any | deny | HQ guest Wi-Fi is internet only. |
| HQ-002 | target | hq | hq-guest | public-dns | dns | allow | Guest DNS is public, the same pattern as the warehouse. |
| HQ-003 | target | hq | hq-guest | internet | web | allow | Visitors at the Toronto office can browse. |
| HQ-004 | target | hq | hq-office | identity | identity | allow | HQ PCs authenticate to dc01 and dc02. |
| HQ-005 | target | hq | hq-office | file-hq01 | smb | allow | HQ staff use the HQ file server. |
| HQ-006 | target | hq | hq-office | app01 | https | allow | The line-of-business app is published on HTTPS. |
| HQ-007 | target | hq | hq-office | sql01 | any | deny | Workstations do not talk to the database. The app does. |
| HQ-008 | target | hq | hq-office | internet | web | allow | Office staff browse. DNS is the domain controller. |
| HQ-009 | target | hq | finance | identity | identity | allow | Finance PCs are domain members. |
| HQ-010 | target | hq | finance | file-hq01 | smb | allow | Finance uses its own share, enforced again with AGDLP. |
| HQ-011 | target | hq | finance | app01 | https | allow | Finance reaches the app over HTTPS. |
| HQ-012 | target | hq | finance | sql01 | any | deny | Finance does not get a direct database session. |
| HQ-013 | target | hq | finance | scanners | any | deny | Finance workstations are not floor devices. |
| HQ-014 | target | hq | hq-wifi | finance | any | deny | Corporate Wi-Fi does not start sessions into the finance VLAN. |
| HQ-015 | target | hq | hq-cameras | nvr-hq01 | camera-ingest | allow | HQ cameras record to nvr-hq01. |
| HQ-016 | target | hq | hq-cameras | dc01 | ntp | allow | HQ cameras take time from the PDC emulator. |
| HQ-017 | target | hq | hq-cameras | any | any | deny | HQ cameras have no internet permit. |
| HQ-018 | target | hq | hq-badge | acs01 | badge | allow | HQ readers report to the access-control server. |
| HQ-019 | target | hq | hq-voice | pbx-hq01 | voice | allow | HQ phones register to the HQ PBX. |
| HQ-020 | target | hq | paw | identity | admin-remote | allow | Tier 0 administration is RDP and WinRM from the PAW VLAN. |
| HQ-021 | target | hq | paw | oob | oob-admin | allow | Hardware management is reached from the PAW only. |
| HQ-022 | target | hq | jump01 | member-servers | admin-remote | allow | Tier 1 uses the jump host for member servers. |
| HQ-023 | target | hq | jump01 | identity | any | deny | The jump host is not a path onto the domain controllers. |
| HQ-024 | target | hq | hq-office | paw | any | deny | Daily PCs do not reach the PAW VLAN. |
| HQ-025 | target | hq | oob | log-hq01 | syslog-tls | allow | UPS, PDU, and hardware controllers send logs to the collector. |
| HQ-026 | target | hq | oob | dc01 | ntp | allow | OOB devices take time from the PDC emulator. |
| HQ-027 | target | hq | any | oob | any | deny | HQ-021 is the exception. Everyone else is denied toward OOB. |
| HQ-028 | target | hq | app01 | sql01 | sql | allow | The app is the only data-center server that opens TCP 1433. |
| HQ-029 | target | hq | any-user | storage | any | no-route | The storage VLAN has no gateway and is not advertised. |
| HQ-030 | target | hq | clients | pki01 | pki-client | allow | Domain members fetch the CRL and request certificates from the issuing CA. |
| HQ-031 | target | hq | hq-dmz | rfc1918 | any | deny | The HQ DMZ does not initiate into the data center. |
| HQ-032 | target | hq | internet | hq-firewall | ipsec | allow | Site-to-site IPsec is the inbound exception on the HQ firewalls. |
| HQ-033 | target | hq | internet | hq-firewall | any | deny | HQ does not publish RDP, the firewall UI, or UDP 1194. |
| SITE-001 | target | intersite | dc01 | dc02 | ad-replication | allow | dc01 on TOR VLAN 20 replicates with dc02 in the data center. |
| SITE-002 | target | intersite | file01 | sql01 | sql | allow | The scanner app writes inventory to sql01. |
| SITE-003 | target | intersite | log01 | log-hq01 | syslog-tls | allow | Warehouse logs forward to the HQ collector. |
| SITE-004 | target | intersite | bak-tor | bak01 | backup-agent | allow | The warehouse backup proxy sends jobs to the HQ backup server. |
| SITE-005 | target | intersite | hq-office | file01 | smb | allow | Named HQ staff reach the warehouse share. The share ACL is the second control. |
| SITE-006 | target | intersite | finance | file01 | any | deny | Finance has no path to the warehouse file server. |
| SITE-007 | target | intersite | warehouse-untrusted | hq-internal | any | deny | Guest, scanners, cameras, badge, and warehouse management stay at the warehouse. |
| SITE-008 | target | intersite | warehouse-servers | oob | any | deny | The warehouse has no route to out-of-band management. |
| SITE-009 | target | intersite | warehouse-servers | storage | any | no-route | Storage is not advertised across the tunnel. |
| AZ-001 | target | azure | aadconnect01 | entra | https | allow | Entra Connect is outbound HTTPS. |
| AZ-002 | target | azure | log-hq01 | sentinel | https | allow | The collector ships with the Azure Monitor Agent over HTTPS. |
| AZ-003 | target | azure | bak01 | azure-backup-pe | https | allow | The offsite copy is a private endpoint. |
| AZ-004 | target | azure | paw | azure-bastion | https | allow | Azure administration from the PAW uses Bastion. |
| AZ-005 | target | azure | hq-office | azure-vms | admin-remote | deny | Office PCs do not open RDP to Azure virtual machines. |
| AZ-006 | target | azure | azure-spokes | warehouse-untrusted | any | deny | Cloud subnets have no path to scanners, cameras, guest, or badge networks. |
| AZ-007 | target | azure | any | azure-spokes | any | deny | Azure Firewall and the NSGs default to deny. |
| ZT-001 | target | remote | ztna | file-hq01 | smb | allow | Staff remote access publishes the HQ file server. |
| ZT-002 | target | remote | ztna | app01 | https | allow | Staff remote access publishes the app over HTTPS. |
| ZT-003 | target | remote | ztna | identity | any | deny | The staff ZTNA pool does not administer domain controllers. |
| ZT-004 | target | remote | ztna | warehouse-mgmt | any | deny | ZTNA is not a management-plane VPN. |
| ZT-005 | target | remote | internet | any-internal | rdp | deny | RDP is not published on any public address. |

## Evidence

```text
[a deny counter from the lab firewall or the core]
```
