Lab design, not production.

# Physical layout

The warehouse floor matches the lab: an office, a floor, docks, and a server room, with a closet switch in each area. The Toronto building adds two office floors and a data center room. Drawings: [diagrams/warehouse-floor.svg](diagrams/warehouse-floor.svg), [diagrams/warehouse-floor.drawio](diagrams/warehouse-floor.drawio), [diagrams/datacenter-racks.svg](diagrams/datacenter-racks.svg), [diagrams/datacenter-racks.drawio](diagrams/datacenter-racks.drawio).

## Warehouse floor

```mermaid
flowchart LR
  subgraph office [Office]
    swo["sw-office closet"]
    srv["Server room: fw01 core01 servers UPS"]
  end
  subgraph floor [Floor]
    swf["sw-floor closet"]
    scan["Scanner Wi-Fi and label printer"]
  end
  subgraph docks [Docks]
    swd["sw-dock closet"]
    dockpc["Dock PCs on the office VLAN"]
  end
  swo --- swf
  swf --- swd
```

| Area | Closet or room | What lands there |
| --- | --- | --- |
| Office | Closet for `sw-office` | Staff PCs, phones, one printer, one AP, one camera |
| Server room | 24U rack beside the office | `fw01`, `core01`, the site servers, patch, UPS. The lab's IT room |
| Floor | Closet for `sw-floor` | Two APs, cameras, label printer, scanner docks |
| Docks | Closet for `sw-dock` | Dock PCs, phones, label printer, AP, cameras |

Dock PCs are staff machines, so they use VLAN 30, the same choice as the lab. Scanners stay on VLAN 40 no matter which closet the AP is in. Cameras stay on VLAN 70. The server VLAN is patched only in the server room, on `core01`.

A badge reader at the staff door and at the dock door is the VLAN 110 addition. The cable home-runs to the server room, not to a floor port in VLAN 30.

## Toronto office

| Room | Gear |
| --- | --- |
| IDF, floor 1 | `sw-hq-f1`, patch, a small UPS, one AP |
| IDF, floor 2 | `sw-hq-f2`, patch, a small UPS, one AP |
| Data center | The racks below. Distribution switches sit here and feed the IDFs |

Finance workstations are on floor 1 in this plan, on VLAN 31, on the same access switch as the rest of the floor. The VLAN is the control. A separate closet for six PCs would be cost without a security gain.

## Data center racks

Two 42U racks and a short media cabinet. Front is cool aisle. The door is badged. The OOB switch is in rack A and is not daisy-chained from an office access switch.

### Rack A, network

| U | Equipment |
| --- | --- |
| 42-40 | Cable management |
| 39-38 | `fw-hq-a` |
| 37-36 | `fw-hq-b` |
| 34-33 | `core-hq` node A |
| 32-31 | `core-hq` node B |
| 29-28 | `core-dc` node A |
| 27-26 | `core-dc` node B |
| 24-23 | Distribution switch A |
| 22-21 | Distribution switch B |
| 18-17 | `oob-sw01` |
| 16-12 | Patch panels |
| 4-1 | Spare. UPS units are floor-standing, not in this rack |

### Rack B, compute

| U | Equipment |
| --- | --- |
| 40-38 | `hv01` |
| 36-34 | `hv02` |
| 32-30 | `hv03` |
| 24-20 | `san01` controllers and disk |
| 16-14 | `bak01` |
| 10-8 | Staging shelf for the offline copy, empty between rotations |

Each hypervisor has a management NIC on `10.30.10.0/24` and a storage NIC on `10.30.28.0/24`. The storage NIC has no default gateway. iLO, iDRAC, or CIMC home-runs to `oob-sw01`.

### Media cabinet

A lockable cabinet in the data center, not a network rack. It holds the offline backup disks and the offline root CA laptop when that laptop is not in use. The root CA is powered off. The cabinet has a different badge group from the server-room door group if the panel supports it. If the panel is one door, the cabinet key is a second control, logged on a paper sheet until the panel can do two groups.

## Power and cooling

Two UPS units feed the two racks on separate circuits if the building has two circuits. If it has one, I record that as a single feed and I do not draw a second utility that is not there. The environmental sensor sits at the top of rack B and alarms to `log-hq01`. A water leak sensor sits on the floor under the cooling unit if a unit is installed. A design that assumes a raised floor and a building generator is a different building. This one is an office server room.

## Evidence

```text
[photos of a lab rack, or left blank]
[circuit count of the room, or left blank]
```
