Lab design, not production.

# Security tooling

Each tool has a job. I would rather have logs in one collector with ten detections I understand than six consoles I do not open. Sentinel is the target system of record for detection. The warehouse lab's `log01`, and the security operations lab, are where I practice the same sources without pretending a tenant is already connected.

```mermaid
flowchart LR
  fw["Firewalls"]
  win["Windows"]
  edr["Endpoints"]
  entra["Entra and mail"]
  col["log01 and log-hq01"]
  wazuh["Wazuh or Elastic, lab path"]
  sent["Sentinel"]
  soar["Playbooks"]
  fw --> col
  win --> col
  col --> wazuh
  col --> sent
  edr --> sent
  entra --> sent
  sent --> soar
```

## NGFW and IPS

| | |
| --- | --- |
| Role | Enforce the policy in the firewall document, and inspect the traffic that is allowed |
| Data sources | The flows themselves. Identity comes from the user mapping if the firewall can read it. I do not depend on that mapping for the zone rules |
| Placement | HA pair at HQ, `fw01` at the warehouse, Azure Firewall in the hub |
| Key configuration | Default deny. IPS on the allowed web and application paths, in alert-and-block for known-bad signatures once I have watched alert-only for a week and recorded what it would have blocked. Guest, scanner, and camera isolation duplicated at the firewall. Management UI not on the WAN. TLS inspection, if I turn it on, uses a subordinate CA I can name, and it stays off for finance traffic to the payment provider so I am not breaking a pinned session to read a card number I do not want |

The lab firewall is pfSense. IPS there is the package I install and record. The product class for the target pair is a current NGFW (FortiGate or Palo Alto Networks are the usual examples).

## SIEM

| | |
| --- | --- |
| Role | One place to ask what an account, a host, and a firewall did |
| Data sources | Windows Security and System, firewall CEF, Entra sign-in and audit, Office 365, Azure activity, Defender alerts, syslog from switches, APs, UPS, and the badge server |
| Placement | `log01` at `10.20.20.12` for the warehouse. `log-hq01` at `10.30.24.10` for HQ. Azure Monitor Agent on `log-hq01` ships to a Log Analytics workspace in Canada Central. Sentinel sits on that workspace |
| Key configuration | Hot retention 90 days. Archive 1 year for identity and access events. These are targets. The workspace is not created in this repo, so there is no workspace ID here. Connectors are turned on one at a time and the first query that returns the source is pasted into the evidence block |

Wazuh, or Elastic with the Wazuh dashboards, is the lab path on the collector when Sentinel is not connected. The security operations lab is the place I practice triage on that path. A detection I cannot explain in the lab is not ready to copy into a Sentinel analytics rule.

## EDR and XDR

| | |
| --- | --- |
| Role | See process, file, and network activity on the endpoint, and isolate a host |
| Data sources | The sensor on Windows 11, Windows Server, and Linux servers |
| Placement | Every managed endpoint. Domain controllers included. Scanners and cameras are out of scope for this agent if the OS cannot run it, and they stay in their VLAN instead |
| Key configuration | Microsoft Defender for Endpoint is the example. Tamper protection on. The device group for servers is separate from workstations. Automated investigation is on for workstations after I have watched one week of actions in audit. Isolation is a playbook step, not a standing auto-response on a domain controller. I do not isolate `dc01` from a rule I have not run in a lab |

Defender for Endpoint alerts flow to Sentinel through the data connector. That is the XDR join: the endpoint alert and the sign-in are in the same workspace.

## SOAR

| | |
| --- | --- |
| Role | Do the first containment steps the same way every time |
| Data sources | Sentinel incidents, or a Wazuh alert in the lab |
| Placement | Sentinel playbooks on Logic Apps, in the same region as the workspace. Shuffle is the lab-class alternative if I am not in a tenant |
| Key configuration | The three playbooks in [detection/playbooks/](../detection/playbooks/). A playbook that disables a user requires an approval step until I have run it against a lab account and recorded the result. Break-glass accounts are excluded from disable automation |

## Vulnerability management

| | |
| --- | --- |
| Role | Tell me which missing fix is on which host, and how old it is |
| Data sources | Defender Vulnerability Management as the example, or a scanner in the class of Tenable or Qualys. Authenticated scans from a scanner in the logging VLAN |
| Placement | The scanner may reach servers on the scan ports. It may not sit in the data VLAN as a general client. Unauthenticated internet scans of our own public addresses, once any exist, come from the scanner's external path |
| Key configuration | Severity and age are the queue, not a single score I paste into a slide. The KQL for aging is in [the SOC folder](../soc/kql/vuln-aging.kql). An exception has an owner and a date |

## Email security

| | |
| --- | --- |
| Role | Stop the phishing mail that R-03 assumes will arrive |
| Data sources | Exchange Online, Defender for Office 365 as the example |
| Placement | The tenant. There is no on-premises mail relay in this design |
| Key configuration | Safe Links and Safe Attachments for the staff mailbox. An outbound spam policy so a compromised mailbox cannot mail the whole address book unnoticed. DMARC, SPF, and DKIM on `contoso.example` when that name is real. Forwarding to an external mailbox is off unless a ticket says otherwise. The phishing playbook starts from a user report or from a detection |

## DNS filtering

| | |
| --- | --- |
| Role | Make a known-bad name fail for internal clients, and keep guest DNS off the domain controllers |
| Data sources | The resolver's query log, shipped to the collector |
| Placement | Internal clients use AD DNS. AD DNS forwards to a filtering resolver (the firewall's DNS filter, or a service in the class of Cisco Umbrella or Quad9). Guest scopes stay on `1.1.1.1` and `1.0.0.1`. The lab's forwarders are `1.1.1.1` and `9.9.9.9` until the filtering resolver is the one I have tested |
| Key configuration | The DC does not recurse for the whole internet on behalf of a scanner beyond the names that scanner needs. Scanners can resolve the app. They do not need a general browsing resolver, and WH-007 denies the path anyway |

## DLP

| | |
| --- | --- |
| Role | Catch a card number or a bulk copy of a confidential share leaving by mail or by the endpoint |
| Data sources | Exchange Online, SharePoint and OneDrive if I turn them on, and the endpoint |
| Placement | Microsoft Purview is the example. Endpoint DLP on the finance and office PCs |
| Key configuration | A policy for payment-card patterns, in test mode first, aimed at mail and at upload. A policy for the confidential sensitivity label leaving the tenant. Test mode means I read the matches before I block. Blocking on day one, with a pattern I have not tuned, trains people to route around it. The payment procedure is still the primary control: the number is typed into the hosted page |

## Backup and immutable storage

| | |
| --- | --- |
| Role | A copy the encrypted host cannot delete |
| Data sources | The backup catalog, sent to `BackupJob_CL` or the vendor's own log, then to the SIEM |
| Placement | `bak-tor` at the warehouse, `bak01` at `10.30.25.10`, an immutable repository the backup server cannot expire early, a private endpoint in `10.50.3.0/24`, and a disk in the media cabinet |
| Key configuration | The 3-2-1-1-0 layout in [data security](../data/data-security.md). Encryption of the backup. Keys stored with the offline process, not only inside the backup server. A restore test on the validation plan |

## PKI

| | |
| --- | --- |
| Role | Certificates for EAP-TLS, HTTPS on internal apps, LDAPS, and the code or device cases I actually have |
| Data sources | CA audit logs, forwarded like any other Windows log |
| Placement | Offline root, powered off, in the media cabinet. Issuing CA `pki01` at `10.30.26.10`. CRL on HTTP inside the network |
| Key configuration | Two-tier AD CS. The root does not issue to users. The issuing CA certificate is 2 years or less in this design, and the root is longer, so I can replace the issuer without touching every trust anchor. Templates for user, computer, and the web server. Auto-enrollment for computers. Private keys are not exportable on the user template. No certificate template that allows the requester to supply any SAN, because that is a path to impersonating a DC |

## Secrets

| | |
| --- | --- |
| Role | Keep passwords and keys out of git, out of scripts, and out of a share |
| Data sources | The vault audit log |
| Placement | gMSA in Active Directory for services. Managed identity in Azure. Azure Key Vault on a private endpoint for application secrets, with purge protection and RBAC |
| Key configuration | No secret in this repository. Break-glass passwords on paper or in a sealed store in the cabinet, not in a mailbox. Key Vault firewall denies public access. The lab scripts already refuse to write a password into a report. I keep that habit |

## How a record moves

1. A Windows DC writes a 4625.
2. Windows Event Forwarding sends it to `log-hq01`.
3. The agent ships it to the workspace.
4. An analytics rule looks for many 4625 events across many accounts from one source.
5. An incident opens. The compromised-account playbook drafts the containment and waits for approval if the action disables a user.
6. The same event is visible in Wazuh when I am working the lab path, so I can practice the question before the connector exists.

## Evidence

```text
[connector name and the first query that returned rows]
[backup job log with the password redacted]
```
