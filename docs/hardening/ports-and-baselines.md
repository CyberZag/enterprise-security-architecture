Lab design, not production.

# Ports, services, and baselines

The firewall policy says which zones may talk. This page says which services exist inside a zone, which ones I turn off on the hosts, and which benchmark I start from. The [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) are the baseline. I record the benchmark version on the day I apply it. I do not type a version number here that I have not opened.

## Ports to allow, by zone

| Zone | Allow | Deny or do not bind |
| --- | --- | --- |
| Identity | DNS 53, Kerberos 88, LDAP 389, LDAPS 636, SMB 445, RPC 135, DFSR 5722, GC 3268/3269, NTP 123, RADIUS 1812/1813 on the NPS server | RDP except from the PAW. WinRM except from the PAW on 5986. No SMB1 |
| Files | SMB 445 from the staff zones that have a share rule | SMB from scanners, guest, cameras, badge |
| App | TCP 443 from office, finance, Wi-Fi, and ZTNA | TCP 1433. The app is a client of SQL, not a database |
| Data | TCP 1433 from `app01` and `file01` | Every other source |
| Logging | syslog TCP 6514, the agent HTTPS outbound | Inbound from user VLANs except the forwarders |
| Backup | the agent port recorded at install, from the backup servers | User VLANs |
| PKI | TCP 443 enrollment, TCP 80 CRL | Enrollment from guest and from the DMZ |
| PAW | outbound admin ports only | Inbound from the office |
| OOB | TCP 443 and 22 from the PAW. Syslog and NTP out | Every other inbound source |
| Scanners | outbound DNS, HTTPS to `file01`, TCP 9100 | Inbound management from the floor. No Telnet on the handheld |
| Cameras | outbound to the NVR and NTP | Inbound from office PCs. The admin path is the PAW or a jump, not a browser on VLAN 30 |
| Printers | IPP 631 and raw 9100 from staff zones | FTP, Telnet, and a default admin password. The admin UI is from the PAW VLAN |
| Guest | DHCP on the guest scope, then public DNS and web | No inbound services at all |
| Network gear | SSH from the admin host, RADIUS, NTP, syslog | Telnet, HTTP management, SNMPv1, SNMPv2c |
| Edge | IPsec, and UDP 1194 on the lab firewall only | The firewall UI on the WAN, RDP, or a published database |
| Azure spokes | HTTPS from the hub path, private endpoints | Public RDP, public SSH, public blob access |

## Services I turn off, and why

| Service | Why it is off |
| --- | --- |
| Telnet, TCP 23 | The password and the session are readable on the path. SSH is the management plane |
| FTP, TCP 21, and TFTP, UDP 69 | Cleartext. Firmware copies, when a device requires TFTP, happen from the PAW during a change window and the service goes back off |
| SNMPv1 and SNMPv2c | The community string is the secret, and it rides in cleartext. SNMP stays off until SNMPv3 is configured with a credential that is not in git |
| SMBv1 | The old dialect is how wormable file-share flaws spread. SMB3 with signing is the file protocol |
| NetBIOS over TCP, UDP/TCP 137-139 | The Active Directory lab turns this off in `Lab-Name-Resolution` because it is a name-poisoning path. DNS on the DC is the resolver |
| LLMNR, UDP 5355 | Same GPO, same reason. A client that cannot find a name should fail, not ask the local segment |
| RDP on the internet, TCP 3389 | ZT-005. Remote Desktop is from the PAW or the jump host, on the inside |
| WinRM HTTP, TCP 5985 | HTTPS on 5986 from the admin VLAN, or the port is closed |
| SSLv3, TLS 1.0, TLS 1.1 | The floor is TLS 1.2, and TLS 1.3 where both ends support it |
| WPS and a shared PSK on the corporate SSID | Corporate Wi-Fi is Enterprise auth. Guest may use a portal. The lab PSK, while it exists, is not written in git |
| UPnP on the firewall | The firewall does not open inbound ports because a client asked |
| Default SNMP communities `public` and `private` | They are not credentials. They are well-known strings |
| A local administrator password that is the same on every PC | Windows LAPS, from the Active Directory lab, one password per machine |
| The print spooler on a domain controller | A DC is not a print server. `file-hq01` or a print server holds the queues |
| Unused switch ports | Shut, access VLAN 999, no PoE required. A live port in VLAN 1 is how an unknown device joins |

WPAD stays off. A client that auto-discovers a proxy will use whatever answers. Servers that need a proxy get `proxy01` by name in their configuration.

## Switch hardening I keep from the lab

These are already written up in the warehouse lab, and they apply to the HQ access switches as well.

| Control | What I want from it |
| --- | --- |
| Port security, violation restrict | A PC port learns a small number of MACs and logs the extra one |
| DHCP snooping on client VLANs | Untrusted access ports cannot answer DHCP. The uplink toward the DHCP server is trusted. Option 82 insertion stays off, as in the lab, because Windows DHCP in that lab is happier without it |
| Dynamic ARP inspection | ARP has to match the snooping binding. Static cameras and printers take a reservation so they have a binding |
| BPDU guard and PortFast | Access ports only. A looped cable or a small switch under a bench err-disables the port. I do not auto-recover it |
| Root guard | On the core's downlinks |
| Native VLAN 999 | No SVI. Not VLAN 1. Not a user VLAN |
| SSH only, VTY access-class | `admin01` in the lab. The PAW subnet in the target. HTTP and HTTPS servers on the switches stay off |
| NTP from the DC, logs at informational | ACL denies are informational. A trap of warnings would hide them |

There is no enable secret and no user password in this repo. I set those on the device.

## CIS baselines

I start from the benchmark and I write down every exception. A benchmark I silently edit is not a baseline.

| Platform | Benchmark I apply | Level | Exceptions I already know I will need |
| --- | --- | --- | --- |
| Windows Server | CIS Microsoft Windows Server benchmark for the version I install | Level 1 | The DC must run DNS, DHCP, Kerberos, and LDAP. A member-server benchmark that expects those off does not get copied onto `dc01` unchanged |
| Windows 11 | CIS Windows 11 Enterprise benchmark for the version I install | Level 1 | LAPS and the screen lock from the lab GPO stay. I do not put standard users in the local administrators group |
| Ubuntu LTS | CIS Ubuntu LTS benchmark for the version I install | Level 1 | `proxy01` and a Linux `app01`, if I use Linux there, keep SSH from the PAW and the collector agent |
| Network OS | CIS benchmark for the switch and firewall OS I install | Level 1 | RADIUS and the VTY access-class are required by this design. A benchmark that wants AAA fully off conflicts with 802.1X, and I document that exception when I turn 802.1X on |

Level 2 settings that break a line-of-business app stay off until I have a lab pass. I would rather have Level 1 applied and an exception list than Level 2 claimed and a pile of undocumented local policy edits.

The Active Directory lab already sets the domain password policy, `Lab-Security-Baseline`, NTLMv2 only, AES for Kerberos, LLMNR off, and Windows LAPS on workstations. Those GPOs are the Windows half of this baseline. I do not create a second, conflicting password GPO.

## Patch cadence

| Class | Target | How |
| --- | --- | --- |
| Exploited edge flaw on the firewall | Emergency change, the next maintenance window is too late | One node of the pair, then the other, once the pair exists |
| Critical on workstations and member servers | 14 days | The update ring or WSUS, recorded when I deploy it |
| Important | 30 days | The same ring |
| Domain controllers | Monthly, one controller at a time | `dc02` first, so TOR keeps `dc01` for DNS while the data center node patches |
| Network gear | Monthly window | Console available, change record filled in |
| Hypervisors | One host at a time | Guests move first. The cluster is three nodes so one can be empty |

These are the targets I would put in a policy. A compliance percentage belongs in the evidence block after a scan, not in this paragraph.

## Evidence

```text
[benchmark version and the exception list]
[patch window result]
```
