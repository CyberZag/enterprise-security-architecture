Lab design, not production.

# Business context and requirements

Contoso Distribution is a fictional company. I use the name because the warehouse lab and the Active Directory lab already use `corp.contoso.local`. Nothing in this repo is a customer network, a real tenant, or a real office.

## What the company does

The company receives goods from suppliers, stores them, and ships them to retail customers. The Toronto office takes orders, runs finance, and runs IT. The warehouse picks, labels, and loads. A hosted payment page collects card payments. The warehouse app records the order, the pick, and the shipment. It does not record a card number.

Subnet size follows the warehouse lab: a `/24` per VLAN. I do not invent a headcount to justify that mask.

## Sites

| Site | What it is | Prefix |
| --- | --- | --- |
| Head office | User network for the Toronto office floors. VLAN N is `10.10.N.0/24` | `10.10.0.0/16` |
| TOR, the warehouse | Office, floor, docks, and the server room from the warehouse network lab. VLAN N is `10.20.N.0/24`. `dc01` is `10.20.20.10` | `10.20.0.0/16` |
| Data center | Compute, identity overflow, backup, and out-of-band. VLAN N is `10.30.N.0/24` | `10.30.0.0/16` |
| Azure, Canada Central | Hub and one spoke. No second region in this design | `10.40.0.0/16` and `10.50.0.0/16` |
| OTT, Ottawa | An OU in the directory, matching the Active Directory lab. No building and no subnet in use | `10.60.0.0/16` reserved |

The data center is a room, not a colocation facility. It has a locked door, two UPS units, and a temperature sensor. It is still one room in one building. The risk register says so.

## Requirements

Each requirement has an identifier I use in the roadmap. The priority is the order I would build, not a claim that a business signed this list.

| ID | Requirement | Priority |
| --- | --- | --- |
| REQ-01 | Staff can sign in with one directory account at either site, and a daily account is not an admin account | Must |
| REQ-02 | TOR keeps the warehouse lab plan: `10.20.0.0/16`, VLAN N = `10.20.N.0/24`, `dc01` at `10.20.20.10` | Must |
| REQ-03 | Guest Wi-Fi reaches the internet and does not reach internal prefixes | Must |
| REQ-04 | Scanners reach the scanner app and a label printer, and they have no internet path | Must |
| REQ-05 | Cameras reach the recorder and NTP, and they have no internet path | Must |
| REQ-06 | Card numbers are entered on a hosted payment page and are not stored on Contoso systems | Must |
| REQ-07 | Customer and employee personal information is classified, access is limited to the job, and retention has a written schedule | Must |
| REQ-08 | Domain administration is tiered, MFA is required, and break-glass sign-in is rare and alerted | Must |
| REQ-09 | Logs from identity, the firewalls, endpoints, and mail land in a collector that is not the host under investigation | Must |
| REQ-10 | Backups have an immutable or offline copy, and a restore test has a place to record the result | Must |
| REQ-11 | Remote staff reach published apps. They do not land on the management plane | Must |
| REQ-12 | The data center management interfaces are on an out-of-band network the office VLAN cannot start a session to | Must |
| REQ-13 | A hybrid tenant can sync identities and receive logs, with private access to Azure storage | Should |
| REQ-14 | Wired corporate ports authenticate with 802.1X once the PKI and NPS path is tested | Should |
| REQ-15 | Badge disable is part of the leaver checklist on the same day as the account disable | Should |
| REQ-16 | Ottawa has a directory OU and a reserved prefix, and no equipment until there is a site | Later |

## What I am not designing

A second data center. A manufacturing line. A cardholder database. A public e-commerce site. An Ottawa office. Those are out of scope so the zones stay small enough to explain and, later, to build in a lab.

## Business hours and support

The warehouse ships on a daytime schedule. Identity and the scanner app are the systems that stop the floor if they stop. Mail and the file shares are the systems that stop the office. I use that to set the recovery targets in [data security](data/data-security.md). The targets are design targets. A timed restore goes in the validation plan.

## Evidence

```text
[planning numbers confirmed with a source, or left blank]
```
