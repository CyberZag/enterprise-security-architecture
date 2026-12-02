Lab design, not production.

# Logical network

Three routed domains sit behind firewalls, plus an Azure hub. The warehouse is the lab I already designed. The head office and the data center are the extension. Azure is the hybrid piece.

```mermaid
flowchart TB
  subgraph internet [Internet]
    saas["Exchange Online, Entra ID, Sentinel"]
    pay["Hosted payment page"]
  end
  subgraph hqedge [HQ edge]
    hqfw["fw-hq-a and fw-hq-b"]
  end
  subgraph office [Office 10.10.0.0/16]
    corehq["core-hq"]
    floors["sw-hq-f1 and sw-hq-f2"]
  end
  subgraph datacenter [Data center 10.30.0.0/16]
    coredc["core-dc"]
    identity["dc01 dc02 aadconnect01"]
    data["app01 sql01 file-hq01"]
    oob["oob-sw01"]
  end
  subgraph warehouse [Warehouse 10.20.0.0/16]
    whfw["fw01"]
    corewh["core01"]
    access["sw-office sw-floor sw-dock"]
  end
  subgraph azure [Azure Canada Central]
    azfw["Azure Firewall 10.40.1.0/26"]
    spoke["Spoke 10.50.0.0/16"]
  end

  saas --- hqfw
  pay --- hqfw
  hqfw --- corehq
  corehq --- floors
  hqfw --- coredc
  coredc --- identity
  coredc --- data
  hqfw --- oob
  hqfw --- whfw
  whfw --- corewh
  corewh --- access
  hqfw --- azfw
  azfw --- spoke
```

The SVG is [diagrams/logical-network.svg](diagrams/logical-network.svg). The draw.io source is [diagrams/logical-network.drawio](diagrams/logical-network.drawio). The Mermaid source is [diagrams/logical-network.mmd](diagrams/logical-network.mmd).

## Where a packet is decided

| Path | Device that decides | Why that device |
| --- | --- | --- |
| Between VLANs inside the warehouse | `core01` | The lab already routes there. The firewall never sees office-to-scanner traffic if the core turns it around |
| Warehouse to the internet, the VPN, or the DMZ | `fw01` | North-south stays on the firewall, including a second copy of the guest, scanner, and camera isolations |
| Between HQ office VLANs | `core-hq` | Same pattern as the warehouse, on `10.10.0.0/16` |
| Between data center server VLANs | `core-dc` | Server-to-server policy lives next to the servers |
| Office to the data center | HQ firewall pair | The two cores do not peer. A finance PC cannot reach SQL just because both are in the building |
| Warehouse to HQ | IPsec between `fw01` and the HQ pair | One tunnel. The warehouse does not dial Azure on its own |
| On-premises to Azure | IPsec from the HQ pair to the Azure VPN gateway, then Azure Firewall | Spokes do not peer straight to the warehouse |
| Out-of-band | A firewall interface on `10.30.11.0/24` | The office core does not carry those frames |
| Storage | No gateway on `10.30.28.0/24` | Hypervisor storage NICs and `san01` only |

## What the lab already is

The warehouse lab is one firewall, one core, and three access switches. Trunks allow VLANs 10, 30, 40, 50, 60, 70, 80, 90, and 999. They do not allow VLAN 20. VLAN 100 is on the firewall, not the core. Native VLAN 999 has no gateway. I keep every one of those choices. VLAN 110 for badges is new, and it is not in the lab base paste. The roadmap adds it to the trunk allow-list when a controller exists.

## What the target adds

An HA pair at HQ, a second firewall at the warehouse after the transit link is renumbered, a data center core, distribution switches for two office floors, an out-of-band switch, and Azure Firewall in the hub. I do not describe the lab's single `fw01` as an HA pair. The bill of materials keeps the lab quantity and the target quantity on separate columns.

## Evidence

```text
[diagram reviewed against a built lab, or left blank]
```
