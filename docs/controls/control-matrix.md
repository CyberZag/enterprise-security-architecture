Lab design, not production.

# Control matrix

Physical, logical, and operational controls for the same company. The framework columns point at the clauses I study. They are not an audit finding and not a pass. Evidence cells stay blank until I have a capture. NIST CSF 2.0 is the function. ISO/IEC 27001:2022 is the Annex A control. SOC 2 is the Trust Services Criteria. PCI DSS is the requirement number, and it applies because a finance PC can reach a payment page even though we do not store card data. PIPEDA is the principle.

## Physical

| ID | Control | What it looks like here | CSF | ISO | SOC 2 | PCI | PIPEDA | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P-01 | Office perimeter | Locked entries, visitor sign-in at the Toronto office and the warehouse office | Protect | A.7.1 | CC6.4 | 9 | Safeguards | |
| P-02 | Badge at staff doors | `acs01`, door groups, disable on the leaver ticket | Protect | A.7.2 | CC6.4 | 9 | Safeguards | |
| P-03 | Data center door | A smaller badge group than the office | Protect | A.7.2 | CC6.4 | 9 | Safeguards | |
| P-04 | Media cabinet | Offline disks and the root CA, second control from the room door | Protect | A.7.2 | CC6.4 | 9 | Safeguards | |
| P-05 | Cameras | Cover the doors and the docks. No internet path. 30-day default | Protect | A.7.4 | CC6.4 | 9 | Safeguards | |
| P-06 | Rack and cable | Servers in rack B, OOB not patched from an office jack | Protect | A.7.8 | CC6.4 | 9 | Safeguards | |
| P-07 | Power | UPS on the racks, network cards on the OOB VLAN | Protect | A.7.11 | A1.2 | 9 | Safeguards | |
| P-08 | Environment | Temperature alarm to `log-hq01`. Leak sensor if cooling is installed | Protect | A.7.11 | A1.2 | 9 | Safeguards | |
| P-09 | Visitor escort | A visitor on guest Wi-Fi is not walked into the data center | Protect | A.7.2 | CC6.4 | 9 | Safeguards | |
| P-10 | Disposal | Clear, purge, or destroy. Badge destroyed after disable | Protect | A.7.14 | CC6.5 | 9 | Safeguards | |

PCI requirement 9 is physical access to systems in scope. With a hosted payment page the in-scope physical area is the finance workspace and any system that could touch a card number someone typed into the wrong place. I still badge the data center, because identity and the database are the crown jewels even when PAN is absent.

## Logical

| ID | Control | What it looks like here | CSF | ISO | SOC 2 | PCI | PIPEDA | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L-01 | Asset and address inventory | The catalogs in this repo | Identify | A.5.9 | CC6.1 | 12 | Accountability | |
| L-02 | Classification | Four classes, labels, ACLs that match | Identify | A.5.12 | C1.1 | 3 | Limiting collection | |
| L-03 | Segmentation | Zones, default deny, storage not routed | Protect | A.8.22 | CC6.6 | 1 | Safeguards | |
| L-04 | Firewall policy | The rule catalog, lab and target phases | Protect | A.8.20 | CC6.6 | 1 | Safeguards | |
| L-05 | Secure configuration | CIS Level 1, exceptions written down | Protect | A.8.9 | CC6.1 | 2 | Safeguards | |
| L-06 | Turned-off services | Telnet, SMBv1, LLMNR, NetBIOS, SNMPv1/v2, WAN RDP | Protect | A.8.9 | CC6.6 | 2 | Safeguards | |
| L-07 | Identity | One forest, tiered accounts, AGDLP | Protect | A.5.16 | CC6.1 | 7, 8 | Safeguards | |
| L-08 | Privileged access | PAW, PIM, JIT as the target, break-glass alerted | Protect | A.8.2 | CC6.3 | 7, 8 | Safeguards | |
| L-09 | Authentication | MFA, phishing-resistant for admins, length 14 and 16 | Protect | A.8.5 | CC6.1 | 8 | Safeguards | |
| L-10 | Lifecycle | Joiner, mover, leaver, including the badge | Protect | A.5.18 | CC6.2 | 7 | Accuracy | |
| L-11 | Access review | Quarterly for finance and VPN, monthly for tier 0 | Protect | A.5.18 | CC6.2 | 7 | Safeguards | |
| L-12 | Service accounts | gMSA, no domain admin, `svc-wms` documented | Protect | A.5.17 | CC6.1 | 8 | Safeguards | |
| L-13 | NAC | 802.1X after the CA and a spare-port test | Protect | A.8.1 | CC6.1 | 1 | Safeguards | |
| L-14 | Remote access | ZTNA for staff, narrow VPN for IT, no WAN RDP | Protect | A.8.20 | CC6.6 | 8 | Safeguards | |
| L-15 | Endpoint | Defender for Endpoint as the example, host firewall GPO | Protect | A.8.7 | CC6.8 | 5 | Safeguards | |
| L-16 | Email and DNS | Defender for Office 365 class, filtering resolver, public DNS for guest | Protect | A.8.23 | CC6.6 | 4 | Safeguards | |
| L-17 | Vulnerability management | Authenticated scan, age as the queue | Identify | A.8.8 | CC7.1 | 11 | Safeguards | |
| L-18 | Encryption | TLS, BitLocker, TDE, backup encryption | Protect | A.8.24 | C1.1 | 3, 4 | Safeguards | |
| L-19 | PKI and secrets | Offline root, Key Vault, nothing in git | Protect | A.8.24 | CC6.1 | 3 | Safeguards | |
| L-20 | DLP | Test mode, then block. Hosted payment page is the primary payment control | Protect | A.8.12 | C1.1 | 3 | Limiting disclosure | |
| L-21 | Logging | Collector on another VLAN, then Sentinel or the lab SIEM | Detect | A.8.15 | CC7.2 | 10 | Safeguards | |
| L-22 | Monitoring | The use cases and the sample dashboard | Detect | A.8.16 | CC7.2 | 10 | Safeguards | |
| L-23 | Cloud boundary | Hub, Azure Firewall, private endpoints, no public blob | Protect | A.5.23 | CC6.6 | 1 | Safeguards | |
| L-24 | Backup | 3-2-1-1-0, one copy the host cannot delete | Recover | A.8.13 | A1.2 |  | Safeguards | |

ISO A.8.12 is data leakage prevention. I am using that clause for L-20. PCI requirement 5 is malware. I left PCI blank on L-24 because backup is not how I would cite the PCI backup expectation in requirement 3 or 12; the recovery story is in the operational rows.

## Operational

| ID | Control | What it looks like here | CSF | ISO | SOC 2 | PCI | PIPEDA | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O-01 | Policies | This repo is the design. A one-page acceptable use is the business document I would add | Govern | A.5.1 | CC2.2 | 12 | Openness | |
| O-02 | Roles | Owner column on every asset and risk | Govern | A.5.2 | CC1.3 | 12 | Accountability | |
| O-03 | Risk register | Qualitative scores, reviewed when the design changes | Govern | A.5.7 | CC3.2 | 12 | Accountability | |
| O-04 | Change management | Standard, normal, and emergency. Backout written before the change. One change at a time in the lab | Protect | A.8.32 | CC8.1 | 6 | Safeguards | |
| O-05 | Patch cadence | 14 days critical, 30 days important, DCs one at a time, edge flaws as an emergency | Protect | A.8.8 | CC8.1 | 6 | Safeguards | |
| O-06 | Logging and monitoring duty | Someone looks at severity-1 the same day. The lab version of "someone" is me, and I write down that I looked | Detect | A.8.16 | CC7.2 | 10 | Safeguards | |
| O-07 | Incident response | The plan in the detection document, three playbooks | Respond | A.5.24, A.5.26 | CC7.3, CC7.4 | 12 | Safeguards | |
| O-08 | Continuity | RPO and RTO targets, one data center, offsite copy | Recover | A.5.29, A.5.30 | A1.2 | 12 | Safeguards | |
| O-09 | Restore test | A dated result in the validation plan | Recover | A.8.13 | A1.3 |  | Safeguards | |
| O-10 | Awareness | A short session for new staff: phishing, badges, and where a card number goes | Protect | A.6.3 | CC2.2 | 12 | Openness | |
| O-11 | Vendor review | A vendor with a tunnel or a badge is a ticket. Access ends with the ticket | Govern | A.5.19 | CC9.2 | 12 | Limiting disclosure | |
| O-12 | Cloud review | Public access on a storage account is a failed change | Govern | A.5.23 | CC6.6 |  | Safeguards | |
| O-13 | Privacy requests | A path for a person to ask what we hold. The business writes the reply | Govern | A.5.34 | P |  | Individual access | |
| O-14 | Tabletop | One exercise a year on ransomware and one on a lost admin account | Respond | A.5.24 | CC7.4 | 12 | Safeguards | |

ISO A.8.32 is change management in the 2022 annex. A.5.34 is privacy and protection of PII. I cite them because those are the clauses I mean. SOC 2 privacy is the P series; I do not pin a sub-criterion I have not mapped line by line.

## How I would use this matrix

Start at a requirement in the business document, find the control, find the firewall rule or the GPO that implements it, and find the evidence cell. An empty evidence cell means I have a design and I do not yet have a capture. I do not fill it to make the row look finished.

## Evidence

```text
[a filled cell points at a capture in the lab repos or in this validation plan]
```
