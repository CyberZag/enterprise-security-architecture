Lab design, not production.

# Assets, classification, and risk

The catalog is [catalog/assets.yaml](../catalog/assets.yaml) and [catalog/risk-register.yaml](../catalog/risk-register.yaml). This page is the same register in prose. Likelihood and impact are integers from 1 to 5 that I assigned so I know what to build first. They are not frequencies, and they are not dollar losses.

## Classification

| Class | Who may have it | Examples in this design |
| --- | --- | --- |
| Public | Anyone, including the internet | A job posting, a shipping brochure |
| Internal | Staff. Not guest Wi-Fi and not the internet | Floor procedures, the phone list, printer queues |
| Confidential | Named roles. Encrypted in transit and at rest | Orders, customer addresses, employee files, camera footage, security logs |
| Restricted | Named admin roles, logged, and kept out of the warehouse app | Directory secrets, keys, break-glass, backups, the management plane. Card data is this class if it ever appears, which the design is built to avoid |

A label is only useful if a system enforces it. The mapping to sensitivity labels is in [data security](data/data-security.md). A share ACL and a firewall rule are the controls that exist on day one. The label is the control I add with the tenant.

## Assets

| ID | Asset | Class | Owner role |
| --- | --- | --- | --- |
| AST-ID | Active Directory and Entra ID | Restricted | identity admin |
| AST-FILE-HQ | HQ file shares | Confidential | IT operations |
| AST-FILE-WH | Warehouse shares and the scanner app | Confidential | warehouse operations |
| AST-SQL | Line-of-business database | Confidential | IT operations |
| AST-PAY | Hosted payment redirect | Restricted | finance |
| AST-CAM-WH | Warehouse camera footage | Confidential | physical security |
| AST-CAM-HQ | HQ camera footage | Confidential | physical security |
| AST-BADGE | Badge and door control | Confidential | physical security |
| AST-NET | Network devices and the management plane | Restricted | IT operations |
| AST-HV | Hypervisor cluster and shared storage | Restricted | IT operations |
| AST-BAK | Backups and offline copies | Restricted | IT operations |
| AST-LOG | Security logs | Confidential | IT operations |
| AST-PAW | Privileged access workstations | Restricted | identity admin |
| AST-END | Staff endpoints | Internal | IT operations |
| AST-FIN | Finance workstations | Confidential | finance |
| AST-SCAN | Handheld scanners | Internal | warehouse operations |
| AST-MAIL | Email | Confidential | IT operations |
| AST-PKI | PKI and keys | Restricted | identity admin |
| AST-PRINT | Printers and label printers | Internal | IT operations |
| AST-VOICE | Phones | Internal | IT operations |
| AST-GUEST | Guest wireless boundary | Public | IT operations |

## Risk register

Score is likelihood times impact. I call 1 to 6 low, 7 to 12 medium, and 13 to 25 high. High means I want the control in place before I call the design buildable. Medium means the control is in the design and I accept the residual until a later phase. Low is still tracked.

| ID | Asset | Score | Rating | Treatment | Control | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | AST-SCAN | 9 | medium | mitigate | Scanner VLAN allows DNS, the scanner app, and label printing | A stolen scanner can still submit what the app allows |
| R-02 | AST-GUEST | 16 | high | mitigate | Guest policy is internet only, with public DNS, at the core and at the firewall | Client isolation has to be on or guests see each other |
| R-03 | AST-END | 16 | high | mitigate | MFA, conditional access, mail filtering, and the phishing playbook | An open session works until it is revoked |
| R-04 | AST-FILE-WH | 15 | high | mitigate | Segmentation, EDR containment, and backups the host cannot delete | Restore time is unmeasured until a test is recorded |
| R-05 | AST-ID | 10 | medium | mitigate | Tiered accounts, OU delegation, Protected Users | Break-glass stays a permanent domain admin |
| R-06 | AST-CAM-WH | 9 | medium | mitigate | Cameras may reach the recorder and NTP | A camera in an office port inherits the office policy |
| R-07 | AST-BADGE | 12 | medium | mitigate | Leaver checklist disables the badge with the account | A cloned badge works until the controller denies it |
| R-08 | AST-NET | 15 | high | mitigate | Vendors arrive through ZTNA to a named host, for a ticket | A vendor box with its own tunnel is a separate review |
| R-09 | AST-BAK | 15 | high | mitigate | 3-2-1-1-0 and a restore test | The zero-error target is unmet until a restore is recorded |
| R-10 | AST-ID | 10 | medium | mitigate | Entra Connect is a member server, administered from a PAW | Hash sync puts hash material in the tenant |
| R-11 | AST-NET | 15 | high | mitigate | A patch window, an emergency window, and a second firewall node | The lab is one firewall until the HA phase |
| R-12 | AST-NET | 12 | medium | mitigate | DHCP snooping, DAI, shut unused ports, BPDU guard | The uplink trust boundary has to be right |
| R-13 | AST-PAY | 15 | high | avoid | Hosted payment page, a finance procedure, and DLP | A photographed card does not pass through DLP |
| R-14 | AST-ID | 9 | medium | mitigate | Two HQ DCs, one warehouse site DC | Warehouse DNS and DHCP are one server |
| R-15 | AST-NET | 10 | medium | mitigate | OOB is a separate switch. Only the PAW may start a session | The data center console is still a local keyboard |
| R-16 | AST-LOG | 12 | medium | mitigate | Forward logs to a collector on another VLAN, then to the SIEM | The forwarder has to be installed before the gap closes |
| R-17 | AST-FILE-HQ | 9 | medium | mitigate | AGDLP, DLP, and no guest path to the share | A photo of a screen bypasses DLP |
| R-18 | AST-BAK | 15 | high | mitigate | Private endpoint and a policy that denies public blob access | A later change can reopen it. The activity log is the backstop |
| R-19 | AST-HV | 10 | medium | mitigate | Dual UPS, room alarms, and an offsite backup copy | There is one data center |
| R-20 | AST-ID | 10 | medium | mitigate | gMSA, AES only, service accounts kept out of domain admins | `svc-wms` remains until the scanner app can use a gMSA |

The statements behind each score are in the catalog. I would rather change a number there, in the open, than hide a "reduced by" claim in a slide.

## Evidence

```text
[no measured incident rate]
```
