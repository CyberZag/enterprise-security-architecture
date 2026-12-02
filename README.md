Lab design, not production.

# Enterprise security architecture

This is the architecture for a fictional Canadian distributor, Contoso Distribution: a head office, the TOR warehouse, a small data center, and a hybrid tenant. The directory is `corp.contoso.local`. TOR is `10.20.0.0/16`, VLAN N is `10.20.N.0/24`, and `dc01` is `10.20.20.10`, the same plan as the [warehouse network lab](https://github.com/CyberZag/small-office-network-lab) (that repo is being renamed warehouse-network-lab). The data center is `10.30.0.0/16` with the same VLAN rule. Identity is the tiered model, AGDLP `Role-` / `Res-` groups, gMSA, and LAPS from the [directory lab](https://github.com/CyberZag/windows-domain-helpdesk-lab). The [security operations lab](https://github.com/CyberZag/security-operations-lab) is the isolated detection test range.

Captures, alert counts, and restore times stay blank until they come from my own session.

## Executive summary

Contoso Distribution receives goods, stores them, and ships them. Staff at the Toronto office run finance, customer orders, and IT. Staff at the warehouse pick and ship. Card payments go to a hosted payment page, so this design does not put card numbers on Contoso systems. Customer and employee records are personal information under PIPEDA. ISO 27001, SOC 2, and PCI DSS are the frameworks I map controls to. This document is not an audit and not a certification.

The security idea is simple. Every zone has a job, and the default is deny. Guest Wi-Fi reaches the internet. Scanners reach the scanner app and a label printer. Cameras reach the recorder. Identity, the database, storage, and out-of-band management sit behind explicit rules. Administration of the domain is a separate account, from a privileged access workstation, with MFA. Logs leave the host that produced them. Backups follow 3-2-1-1-0, and one copy is immutable or offline. The warehouse lab already builds TOR on one pfSense firewall and one core. The target adds a high-availability edge, the `10.30.0.0/16` data center, and an Azure hub in Canada Central.

```mermaid
flowchart TB
  inet["Internet and SaaS"]
  hqfw["HQ firewall pair"]
  whfw["Warehouse firewall"]
  azfw["Azure Firewall"]
  office["Head office 10.10.0.0/16"]
  dc["Data center 10.30.0.0/16"]
  wh["TOR warehouse 10.20.0.0/16"]
  spoke["Azure spoke 10.50.0.0/16"]

  inet --- hqfw
  inet --- whfw
  inet --- azfw
  hqfw --- office
  hqfw --- dc
  hqfw --- whfw
  hqfw --- azfw
  azfw --- spoke
```

The drawing is [docs/architecture/diagrams/logical-network.svg](docs/architecture/diagrams/logical-network.svg). The draw.io source is [docs/architecture/diagrams/logical-network.drawio](docs/architecture/diagrams/logical-network.drawio).

## Naming across the labs

`dc01` is `10.20.20.10` on TOR VLAN 20 in both labs and in this design. `dc02` is the second controller, at `10.30.20.11` in the data center. The full map is in [docs/network/ip-plan-and-routing.md](docs/network/ip-plan-and-routing.md).

| Name | Where | Address |
| --- | --- | --- |
| `dc01` | TOR VLAN 20 | `10.20.20.10` |
| `dc02` | Data center VLAN 20 | `10.30.20.11` |
| `fw01` | TOR edge | `10.20.1.1` |
| `file01`, `log01`, `nvr01`, `pbx01` | TOR VLAN 20 | `10.20.20.11` through `10.20.20.14` |
| `core01` and the access switches | TOR VLAN 10 | as in the lab |

## Repo map

| Path | What it is |
| --- | --- |
| [docs/01-business-and-requirements.md](docs/01-business-and-requirements.md) | The company, the sites, and the requirements |
| [docs/02-assets-classification-risk.md](docs/02-assets-classification-risk.md) | Assets, classification, and the risk register |
| [docs/03-compliance.md](docs/03-compliance.md) | How the design maps to the frameworks |
| [docs/architecture/logical-network.md](docs/architecture/logical-network.md) | Logical network |
| [docs/architecture/physical-layout.md](docs/architecture/physical-layout.md) | Warehouse floor, closets, and data center racks |
| [docs/architecture/zones-and-flows.md](docs/architecture/zones-and-flows.md) | Trust boundaries, Purdue-style zones, and data flows |
| [docs/architecture/diagrams/README.md](docs/architecture/diagrams/README.md) | Mermaid, SVG, and draw.io |
| [docs/infrastructure/bill-of-materials.md](docs/infrastructure/bill-of-materials.md) | Bill of materials by role |
| [docs/network/ip-plan-and-routing.md](docs/network/ip-plan-and-routing.md) | VLANs, addresses, and routing |
| [docs/network/segmentation-nac-remote.md](docs/network/segmentation-nac-remote.md) | Segmentation, 802.1X, DMZ, VPN, and ZTNA |
| [docs/network/firewall-policy.md](docs/network/firewall-policy.md) | Firewall policy |
| [docs/hardening/ports-and-baselines.md](docs/hardening/ports-and-baselines.md) | Ports, services, and CIS baselines |
| [docs/iam/identity-and-access.md](docs/iam/identity-and-access.md) | Hybrid identity, tiering, MFA, and lifecycle |
| [docs/tooling/security-stack.md](docs/tooling/security-stack.md) | The security tools and how they connect |
| [docs/soc/dashboard.md](docs/soc/dashboard.md) | SOC panels, KQL, and the sample dashboard |
| [docs/data/data-security.md](docs/data/data-security.md) | Classification, encryption, backup, retention, disposal |
| [docs/controls/control-matrix.md](docs/controls/control-matrix.md) | Physical, logical, and operational controls |
| [docs/detection/detection-and-response.md](docs/detection/detection-and-response.md) | Log sources, MITRE use cases, and the IR summary |
| [docs/detection/playbooks/README.md](docs/detection/playbooks/README.md) | Phishing, compromised account, ransomware containment |
| [docs/roadmap/phases-checklist-validation.md](docs/roadmap/phases-checklist-validation.md) | Phases, checklist, and the test plan |
| [docs/decisions/README.md](docs/decisions/README.md) | Decision records |
| [catalog/ip-plan.yaml](catalog/ip-plan.yaml) | Addresses, assets, risks, the bill of materials, and firewall rule IDs |

## Skills this design shows

| Skill | Where it is |
| --- | --- |
| Read a subnet and name the zone, the gateway, and the switch that should carry it | [IP plan](docs/network/ip-plan-and-routing.md) and the warehouse lab |
| Say which flows are allowed and why the others are denied | [Firewall policy](docs/network/firewall-policy.md) |
| Build a directory with tier 0 / 1 / 2, AGDLP, gMSA, and LAPS | [Identity](docs/iam/identity-and-access.md) and the directory lab |
| Explain hybrid identity, conditional access, and a small Azure hub | [Identity](docs/iam/identity-and-access.md) and [routing](docs/network/ip-plan-and-routing.md) |
| Harden Windows, Linux, and network devices from a CIS baseline, and name the exceptions | [Hardening](docs/hardening/ports-and-baselines.md) |
| Turn logs into use cases, map them to MITRE ATT&CK, and write the response | [Detection](docs/detection/detection-and-response.md) and the security operations lab |
| Set backup, restore, and data-handling targets a business can test | [Data security](docs/data/data-security.md) |
| Treat the badge system, the cameras, and the data center room as part of the same design | [Physical layout](docs/architecture/physical-layout.md) and [controls](docs/controls/control-matrix.md) |

## How to check this repo

The catalogs are the source for addresses, assets, risks, the bill of materials, and firewall rule IDs. The script checks that the markdown names every ID, that the subnets do not overlap, that the warehouse lab prefixes are unchanged, and that addresses stay in [RFC 1918](https://www.rfc-editor.org/info/rfc1918) or [RFC 5737](https://www.rfc-editor.org/info/rfc5737). GitHub Actions runs the same checks, plus markdown lint, YAML lint, and a link check.

```bash
python3 -m pip install pyyaml yamllint
python3 scripts/validate_docs.py
python3 -m yamllint -c .yamllint.yaml .
npx --yes markdownlint-cli2@0.17.2
```

## Sample data

The [SOC dashboard](docs/soc/dashboard.html) uses sample figures so the layout has something to show. The page says SAMPLE DATA. Those figures are not from a tenant, a sensor, or a lab run. The KQL files are the queries I would run. They are not results.

## Authorship

Documentation was drafted with AI-assisted tooling and is validated in my lab.
