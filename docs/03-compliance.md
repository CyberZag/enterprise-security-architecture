Lab design, not production.

# Frameworks this design is built against

I study these as control frameworks. Contoso Distribution does not hold a certification in this repo, and I do not write an audit opinion. Where a control in [the matrix](controls/control-matrix.md) names a framework, it means the design is aimed at that control.

## ISO/IEC 27001:2022

I use Annex A as the catalog. The design leans on these clauses:

| Topic in this design | Annex A |
| --- | --- |
| Policies, roles, and the risk register | A.5.1, A.5.2, A.5.7 |
| Asset inventory and classification | A.5.9, A.5.12 |
| Access control, identity, authentication, and reviews | A.5.15, A.5.16, A.5.17, A.5.18 |
| Cloud services | A.5.23 |
| Incidents and continuity | A.5.24, A.5.26, A.5.29, A.5.30 |
| Training | A.6.3 |
| Physical security, utilities, and disposal | A.7.1, A.7.2, A.7.4, A.7.8, A.7.11, A.7.14 |
| Endpoints, privileged access, malware, vulnerabilities, configuration | A.8.1, A.8.2, A.8.5, A.8.7, A.8.8, A.8.9 |
| Backups, logging, monitoring | A.8.13, A.8.15, A.8.16 |
| Network security, segmentation, web filtering, cryptography | A.8.20, A.8.21, A.8.22, A.8.23, A.8.24 |

A statement of applicability would mark each Annex A control as applied, excluded, or not applicable, with a reason. I have not written that statement. The control matrix is the working list I would turn into one.

## SOC 2

SOC 2 is a report on controls a service organization operated over a period. This design is not that report. I still use the Trust Services Criteria as a way to check that I have an owner, a logical boundary, monitoring, change control, and a recovery path.

| Criteria I am aiming at | Where |
| --- | --- |
| CC6 logical access and boundaries | Identity, firewall policy, segmentation |
| CC7 monitoring, events, and response | Logging, the use cases, the playbooks |
| CC8 change management | The operational controls |
| A1 availability and recovery | Backup design and the RTO / RPO targets |
| C1 confidentiality | Classification, encryption, DLP |
| Privacy criteria | The PIPEDA section below, for employee and customer personal information |

## PCI DSS

The payment design is a hosted payment page. The customer enters the card number on the provider's page. Contoso systems store the order and a provider reference. They do not store the PAN, the CVV, or track data. That is the scope reduction I want, in the spirit of the SAQ A pattern. It is a design intent. It is not a completed SAQ and not an Attestation of Compliance.

The requirements I still have to meet, because a finance PC can reach the payment page and a person could type a number into the wrong box:

| Requirement | What this design does |
| --- | --- |
| 1. Network security controls | The finance VLAN is separate, and the database is not reachable from workstations |
| 2. Secure configurations | CIS baselines and the port-hardening list |
| 3. Stored account data | The system is built so there is no stored account data. DLP watches for the pattern anyway |
| 4. Transmission | TLS to the provider. No card number in email |
| 7 and 8. Access | Named finance roles, MFA, no shared till login |
| 10. Logging | The finance VLAN and the admin path are logged |
| 11. Testing | Vulnerability management on the finance PCs, recorded in the validation plan |
| 12. Policy | The payment procedure is an operational control: the number is typed only into the hosted page |

If a future project stores a PAN, this scope statement is void and the design has to be redone. I would stop and re-scope before that project ships.

## PIPEDA

The company is Canadian. Employee records and customer order records are personal information. I use the ten principles in Schedule 1 of PIPEDA as the privacy requirements.

| Principle | What this design does |
| --- | --- |
| Accountability | A named role owns the inventory and the retention schedule |
| Identifying purposes | Collection is for employment, orders, shipping, and security logs |
| Consent | The business writes the notice. This repo does not invent consent language |
| Limiting collection | The warehouse app collects the fields it ships with. It does not collect a card number |
| Limiting use, disclosure, and retention | Retention targets are in the data-security document, and a business owner confirms them |
| Accuracy | Movers update the directory and the badge record from the same ticket |
| Safeguards | The controls in this repo are the safeguards |
| Openness | A public privacy notice is a business document, linked here when it exists |
| Individual access | A request process is an operational control, with a place in the leaver and access notes |
| Challenging compliance | A contact role is named in the control matrix |

Security logs can contain personal information, including a username and a source address. They are Confidential, retained for the log schedule, and restricted to the people who investigate.

## NIST and CIS

I use the NIST Cybersecurity Framework 2.0 functions (Govern, Identify, Protect, Detect, Respond, Recover) as the outline of the control matrix. Incident handling follows the phases I study from NIST SP 800-61: prepare, detect and analyze, contain, eradicate, recover, and learn. Media disposal follows the clear, purge, and destroy outcomes in NIST SP 800-88.

CIS Benchmarks are the configuration baselines in the hardening document. CIS Controls v8 are the program-level list I would track beside Annex A. Control 18, an external security test, is work for a tester the business engages. This repo does not contain a test report.

## Evidence

```text
[no certification, no SAQ, no SOC report claimed]
```
