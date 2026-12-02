Lab design, not production.

# Zones, trust boundaries, and data flows

The warehouse is a distribution floor, not a plant. I still use Purdue levels for the OT and IoT gear, because cameras, badges, scanners, and dock equipment do not belong in the office VLAN. The drawing is [diagrams/security-zones.svg](diagrams/security-zones.svg) and [diagrams/security-zones.drawio](diagrams/security-zones.drawio).

```mermaid
flowchart TB
  l5["Level 5: internet, guest, SaaS"]
  l4["Level 4: HQ office, identity, files"]
  l35["Level 3.5: DMZ"]
  l3["Level 3: warehouse operations, scanners, site DC"]
  l2["Level 2: NVR, access control, label printers"]
  l1["Level 1: door controllers and camera encoders"]
  l0["Level 0: readers, door contacts, camera heads"]
  l5 --- l4
  l4 --- l35
  l4 --- l3
  l3 --- l2
  l2 --- l1
  l1 --- l0
```

| Level | What sits there | Trust |
| --- | --- | --- |
| 0 | Door contacts, readers, camera heads | The device can see the physical world. It does not route |
| 1 | Door controllers, camera encoders | Talks upward to one server |
| 2 | `nvr01`, `nvr-hq01`, `acs01`, label printers | Talks to level 1 and to NTP. No internet |
| 3 | Scanners, `file01`, `dc01`, dock PCs | Operations. Scanners are narrower than the dock PCs |
| 3.5 | `portal01` and the HQ DMZ | Starts outbound. Does not start inbound to `10.0.0.0/8` |
| 4 | HQ office, finance, `dc01`, `dc02`, files, the app, the database | Enterprise IT. The database is a zone inside this level |
| 5 | Internet, guest, Exchange Online, the payment provider | Untrusted, or a named SaaS destination |

## Trust boundaries

| Boundary | Crossing that is allowed |
| --- | --- |
| Internet to the edge | IPsec from the other site and from Azure. Lab OpenVPN on `fw01` only, until that phase is retired |
| Guest to internal | None. Public DNS, then web to the internet |
| DMZ to internal | None initiated by the DMZ |
| Scanners to IT | DNS, HTTPS to `file01`, TCP 9100 to the label printers |
| Cameras to IT | Recorder and NTP |
| Badge to IT | The access-control server |
| Office to the database | None. The app server is the client of SQL |
| Users to OOB or storage | None. Storage has no route. OOB accepts the PAW |
| Staff ZTNA to identity | None. Published file and app only |
| Warehouse to Azure | Through HQ. No direct warehouse tunnel in this design |

## Data flows

The flow drawing is [diagrams/data-flows.svg](diagrams/data-flows.svg) and [diagrams/data-flows.drawio](diagrams/data-flows.drawio).

| Flow | From | To | Data class | Control |
| --- | --- | --- | --- | --- |
| Sign-in | A domain PC | `dc01` or `dc02` | Restricted | Kerberos, LDAPS where the client supports it, the tier model |
| File share | Office or Wi-Fi | `file-hq01` or `file01` | Confidential | SMB signing, AGDLP, the VLAN rule |
| Scan | Handheld | `file01` TCP 443 | Confidential | Scanner VLAN, WPA2-Enterprise or WPA3 if the device supports it |
| Inventory write | `file01` | `sql01` TCP 1433 | Confidential | One host, one port, across the tunnel |
| Payment | Finance browser | Hosted payment page | Restricted | The number stays on the provider. TLS. No PAN column |
| Mail | Outlook | Exchange Online | Confidential | The mail gateway and the phishing detections |
| Footage | Camera | NVR | Confidential | No internet permit on the camera VLAN |
| Badge event | Reader | `acs01` | Confidential | Badge VLAN, syslog to the collector |
| Directory sync | `aadconnect01` | Entra ID | Restricted | Outbound HTTPS from one server |
| Logs | Hosts and firewalls | `log01` or `log-hq01`, then Sentinel | Confidential | TLS syslog or the agent, a different VLAN from the source |
| Backup | Workloads | `bak01`, then the private endpoint, plus an offline disk | Restricted | 3-2-1-1-0 |
| Admin | `paw01` | DCs, OOB, Bastion | Restricted | The PAW VLAN, MFA, tier 0 account |

Same-VLAN traffic does not cross a firewall. Two finance PCs can talk on the access switch. The host firewall from Group Policy is the control for that path, which is the same idea as `Lab-Firewall-Baseline` in the Active Directory lab.

## Evidence

```text
[a traced flow from a lab session, or left blank]
```
