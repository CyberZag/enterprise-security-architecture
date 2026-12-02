Lab design, not production.

# Detection and response

The [security operations lab](https://github.com/CyberZag/security-operations-lab) is the isolated detection test range. This page is the detection design that range plugs into. I do not publish counts, and I do not publish a result I did not capture.

## Log sources by zone

| Zone | Source | What I want in the collector | Transport |
| --- | --- | --- | --- |
| Identity | `dc01`, `dc02` | 4624, 4625, 4648, 4672, 4720, 4722, 4725, 4726, 4728, 4729, 4732, 4733, 4740, 4768, 4769, 4771, 4776, 5136 | WEF to `log-hq01` |
| Entra ID | Sign-in and audit logs | Failures, risky sign-ins, role activation, MFA changes | Connector to Sentinel |
| Mail | Defender for Office 365 | Phish, malware, forwarding rules | Connector |
| Office and finance | Endpoints | Defender alerts, process creation if I turn on the advanced audit | Sensor |
| Servers | Member servers | The same Windows events, plus the host firewall drops | WEF |
| Warehouse floor | `core01`, access switches | ACL denies, DHCP snooping, port-security, err-disable, admin logins | Syslog, informational and up |
| Edge | Firewalls | Denies for guest, scanner, camera, and WAN. IPsec and VPN failures | CEF or syslog to the collector |
| Guest and cameras | The deny rules | A counter that moves when I test | Firewall log |
| Badge and NVR | `acs01`, NVRs | Door denies, recorder admin logons | Syslog |
| OOB | UPS, PDU, hardware controllers | Power and admin sessions | Syslog TLS to `log-hq01` |
| Azure | Activity log, NSG flow if I enable it, Firewall logs | Control-plane changes and denied flows | Diagnostic settings |
| Backup | `bak01` | Job success and failure | The vendor log, shaped toward `BackupJob_CL` |

The event IDs match the forward list in the Active Directory lab. 4769 with encryption type 0x17 would be RC4, which this design turns off, so that value is the thing I would notice.

## Use cases

| ID | What I am looking for | MITRE | Logs | Response |
| --- | --- | --- | --- | --- |
| UC-01 | Many failed passwords, many accounts, one source | [T1110.003](https://attack.mitre.org/techniques/T1110/003/) | 4625, 4771, SigninLogs | Compromised-account playbook if one then succeeds. Otherwise reset is the wrong first move |
| UC-02 | A single account failing, then locking | [T1110](https://attack.mitre.org/techniques/T1110/) | 4625, 4740 | Read the caller computer before unlock, as the lab already says |
| UC-03 | New member of Domain Admins or the tier 0 role | [T1098](https://attack.mitre.org/techniques/T1098/), [T1078](https://attack.mitre.org/techniques/T1078/) | 4728, 4732 | Severity 1. Confirm the change ticket. If there is no ticket, remove the member |
| UC-04 | A service ticket for a service account with RC4 | [T1558.003](https://attack.mitre.org/techniques/T1558/003/) | 4769 | Find the account. If it is not a gMSA, plan the replacement. I do not need the ticket contents |
| UC-05 | Tier 0 logon on a workstation | [T1078](https://attack.mitre.org/techniques/T1078/) | 4624, 4672 | That account does not belong on a daily PC. The session is closed and the password is changed |
| UC-06 | Phishing report or a mail detection | [T1566](https://attack.mitre.org/techniques/T1566/) | Defender for Office 365, the user report | Phishing playbook |
| UC-07 | Inbox rule forwarding mail outside | [T1114](https://attack.mitre.org/techniques/T1114/) | Mailbox audit | Remove the rule. Treat the account as compromised if the user did not create it |
| UC-08 | Ransomware behavior or a flood of file renames | [T1486](https://attack.mitre.org/techniques/T1486/), [T1490](https://attack.mitre.org/techniques/T1490/) | EDR, file server | Ransomware playbook. Check that backup deletion was attempted |
| UC-09 | RDP from the internet | [T1021.001](https://attack.mitre.org/techniques/T1021/001/) | Firewall, 4624 type 10 | There should be no such session. Contain the host that accepted it |
| UC-10 | Guest or a scanner reaching a DC | [T1046](https://attack.mitre.org/techniques/T1046/) | Firewall deny, or a 4624 that should not exist | If it is a deny, the control worked. If it is a success, the ACL is wrong and this is severity 1 |
| UC-11 | LLMNR or NetBIOS after the GPO | [T1557.001](https://attack.mitre.org/techniques/T1557/001/) | Client logs, a packet on the lab segment | The GPO did not apply. Fix the GPO. I do not run a poisoning exercise against a network I do not own |
| UC-12 | Entra Connect or a privileged role activated outside a ticket | [T1078.004](https://attack.mitre.org/techniques/T1078/004/) | Entra audit, PIM | Confirm the activation. Break-glass sign-in is severity 1 even when it is legitimate |
| UC-13 | A storage account or a firewall rule opens a path that the design keeps private | [T1537](https://attack.mitre.org/techniques/T1537/) | Azure activity log | Revert the change. Confirm who approved it. This is the backstop for R-18 |
| UC-14 | A new user created outside the joiner ticket | [T1136](https://attack.mitre.org/techniques/T1136/) | 4720, Entra audit | Disable the account until the ticket exists |
| UC-15 | Backup jobs failing, or a backup admin signing in at an odd hour | [T1490](https://attack.mitre.org/techniques/T1490/) | Backup log, 4624 on `bak01` | Treat backup failure as an incident, not as a queue for next week |
| UC-16 | EDR sensor silent on a managed PC | [T1562](https://attack.mitre.org/techniques/T1562/) | DeviceInfo, the sensor health state | Find the PC. Reinstall the sensor or isolate it if the user cannot explain the gap |

A technique link is the behavior I want a rule for. It is not a procedure. The security operations lab is where I practice with lab mail and lab hosts.

## Analytics rules I would create first

| Rule | Logic, in words | Severity |
| --- | --- | --- |
| Spray | More than 10 failed sign-ins, more than 5 accounts, one source address, 15 minutes | Medium, high if one success follows |
| Privileged group | 4728 or 4732 for Domain Admins, Enterprise Admins, Schema Admins, or `Role-Tier0-Admins` | High |
| Break-glass | Any sign-in by `bg-01` or `bg-02` | High |
| Firewall isolation | A permit log from the guest, scanner, or camera subnet toward `10.30.20.0/24` | High |
| Backup | A failed job for `sql01` or `file01` two intervals in a row | Medium |

Thresholds are starting points. I change them after I see the lab's normal noise. I do not publish a tuned number as if I had measured it.

## Incident response summary

I use the phases I study from NIST SP 800-61: prepare, detect and analyze, contain, eradicate, recover, and learn. Severity is how I decide who gets out of bed. The times are design targets for a small team, not a measured SLA.

| Severity | Example | Target to start containment |
| --- | --- | --- |
| 1 | Ransomware moving, tier 0 compromised, break-glass sign-in, guest reaching a DC | As soon as the alert is seen |
| 2 | A confirmed phish with credentials submitted, a finance mailbox forwarding out | Within the same business day, sooner if the mailbox is still sending |
| 3 | A scanner VLAN deny that is working as designed and needs a rule review, a single locked account | Next business day |
| 4 | A policy question, a false positive I have already explained | The weekly review |

Roles on a small team fold together. I still name them so a tabletop has seats:

| Role | Job |
| --- | --- |
| Incident lead | Decides severity, keeps the timeline, calls the phases |
| Identity | Accounts, tokens, CA, Entra |
| Network | Firewall, isolation of a VLAN, the tunnel |
| Endpoint | EDR containment, the image |
| Business contact | Tells the warehouse and finance what they cannot do, and what they can |
| Scribe | Writes what was done, in order, with the time in UTC |

Communication stays on a channel that does not depend on the mailbox under investigation. If mail is the thing that is compromised, the update goes by phone to the business contact.

Legal and privacy: a breach of personal information under PIPEDA is a business decision about notification. I preserve the logs and I do not write the customer notice myself in the middle of containment. The lead records that the question was raised.

Prepare means this document, the playbooks, the backups, the break-glass accounts, and a tabletop. Detect and analyze means the use cases above, plus a human reading the first alert before an automation disables a person. Contain means the playbook for that case. Eradicate means the account, the host, or the rule is back to the design. Recover means the restore test path, used for real. Learn means a short note: what the control did, what it did not do, and which evidence cell is still empty.

I do not pay a ransom as a step in the plan. I do not wipe a host before the lead says the copy we need is safe.

## Evidence

```text
[tabletop date]
[an alert I triaged in the security operations lab]
```
