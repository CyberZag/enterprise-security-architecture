Lab design, not production.

# Roadmap, checklist, and validation

I build this in phases so the warehouse lab and the Active Directory lab stay the things I can demonstrate, and the head office, the data center, and the tenant are added when the previous phase has evidence. A phase is done when its exit evidence is filled in. An empty block means I have not done that part.

## Phases

| Phase | Name | Entry | Work | Exit |
| --- | --- | --- | --- | --- |
| 0 | This design | The three lab repos exist | Requirements, catalogs, diagrams, policy | This repo reviewed, CI green |
| 1 | Directory | Phase 0 | The Active Directory lab: OUs, AGDLP, tiered accounts, GPOs, LAPS, the lifecycle scripts | `dsacls` and `gpresult` pasted into that lab's evidence blocks |
| 2 | Warehouse network | Phase 1 can be a single DC | The warehouse lab: VLANs, `fw01`, `core01`, the three access switches | A guest deny, a scanner path, and a camera deny captured in that lab |
| 3 | Host and switch hardening | Phase 2 | CIS Level 1 start, the services-off list, DHCP snooping and DAI as the lab already specifies | Exception list written. One err-disabled port explained |
| 4 | Collectors | Phase 2 | `log01` receiving firewall and switch syslog, Windows events from the DC | One 4625 and one firewall deny in the collector |
| 5 | Detection practice | Phase 4 | The security operations lab: triage, phishing, the three playbooks on lab data | A ticket in that lab that names a use case from this repo |
| 6 | HQ and data center | Hardware or a larger lab | Firewall pair, `core-hq`, `core-dc`, three hypervisors, OOB switch | A PAW can reach OOB. An office PC cannot |
| 7 | Hybrid identity | Phase 1 and a tenant I control | Routable UPN, Entra Connect on `aadconnect01`, the conditional access policies | A test user with MFA. Break-glass excluded and alerted |
| 8 | EDR and vulnerabilities | Phase 6 or the lab clients | Defender for Endpoint or the lab sensor, an authenticated scan | One host's sensor health and one vulnerability exported, with no invented totals |
| 9 | Backup | Phase 6 | `bak01`, an immutable or offline copy, warehouse proxy | A restore of one file, timed, written below |
| 10 | PKI and 802.1X | Phase 9 can wait. PKI is the entry | Offline root, `pki01`, EAP-TLS on one spare port | The spare port authenticates and the console is still open |
| 11 | Physical security | A panel to talk to | `acs01`, VLAN 110, leaver checklist includes the badge | A test badge dies when the account is disabled |
| 12 | Azure landing zone | Phase 7 | Hub, Azure Firewall, Bastion, private endpoint, diagnostic settings | A storage account that is not public, shown from the activity log |
| 13 | Automation | Phases 5 and 7 | The three playbooks in Sentinel or Shuffle, with approval on disable | A lab account disabled by the playbook and re-enabled by me |
| 14 | Tabletop | Phases 5 and 9 | Ransomware and lost admin, on paper or in the lab | Notes in the evidence block below |

Phase 6 is a lab build with virtual machines if I do not have a room. The addresses stay the same so the policy does not fork.

## Implementation checklist

| Item | Phase | Done |
| --- | --- | --- |
| Warehouse VLANs match `10.20.0.0/16` in the catalog | 2 | |
| VLAN 20 absent from access trunks | 2 | |
| VLAN 100 on the firewall only | 2 | |
| Guest DNS is public | 2 | |
| Tier 0 account is not the daily account | 1 | |
| Help desk ACL stops at the site user OU | 1 | |
| LAPS on workstations, not on DCs | 1 | |
| LLMNR and NetBIOS off | 1 | |
| SMB1 off | 3 | |
| Telnet and SNMPv1 off | 3 | |
| Syslog to `log01` at informational | 4 | |
| WEF from the DC | 4 | |
| No secret in git | 0 | |
| Finance VLAN cannot open TCP 1433 | 6 | |
| OOB reachable from the PAW only | 6 | |
| Entra Connect is not on a DC | 7 | |
| CA policies created and a test user passed MFA | 7 | |
| Backup copy the host cannot delete | 9 | |
| One restore recorded | 9 | |
| 802.1X on one spare port | 10 | |
| Badge disable on a leaver test | 11 | |
| Storage account public access denied | 12 | |
| Playbook tested on a lab account | 13 | |

## Validation plan

Each test has a pass condition. The result column is for a capture. I leave it blank in git until I have one.

| Test | Pass condition | Result |
| --- | --- | --- |
| Guest to `10.20.20.10` | The session does not establish. The deny is logged | |
| Guest to the internet | Name resolution uses public DNS and the page loads | |
| Scanner to `file01` TCP 443 | The app answers | |
| Scanner to the internet | The session does not establish | |
| Camera to `nvr01` | The recorder shows the camera | |
| Camera to the internet | The session does not establish | |
| Office PC SSH to a switch | Denied, except `admin01` in the lab | |
| Two office PCs, same VLAN | They can talk. The core ACL is not in that path | |
| Finance PC to `sql01` TCP 1433 | Denied, once phase 6 exists | |
| Office PC to `10.30.11.0/24` | Denied | |
| PAW to a hardware controller | HTTPS opens | |
| DC replication | `dc01` at `10.20.20.10` and `dc02` at `10.30.20.11` replicate after phase 6 | |
| `file01` to `sql01` | TCP 1433 from that host only | |
| OpenVPN or ZTNA | The published app opens. The management VLAN does not | |
| WAN scan of the firewall | No RDP, no firewall UI | |
| 4625 reaches the collector | The event is there with the right time | |
| MFA for a test user | The user cannot finish sign-in without the second factor | |
| Break-glass exclusion | The account can sign in, and an alert fires | |
| BitLocker recovery | The key is in the directory, not in the ticket | |
| Restore of one file | File matches, time recorded below | |
| 802.1X spare port | Success, console still open | |
| Leaver | Account disabled, badge dead, VPN group empty | |
| Public storage | The policy denies public blob access | |

### Restore record

```text
[system]
[time started, UTC]
[time the file was usable, UTC]
[who checked the file]
```

### Tabletop record

```text
[date]
[scenario]
[what the control did]
[what is still empty]
```

### Hardening record

```text
[benchmark name and version]
[exceptions]
```

## Evidence

```text
[phase I am actually in]
```
