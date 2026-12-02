Lab design, not production.

# ADR-006: One tunnel to Azure

## Status

Accepted.

## Context

The warehouse could dial Azure on its own, which would keep the cloud path up when HQ is down.

## Decision

Only the HQ firewall pair peers with the Azure VPN gateway. Warehouse traffic to Azure goes HQ first. Spokes route through Azure Firewall. There is no ExpressRoute in this design.

## Consequences

An HQ outage takes the cloud path and the SQL path with it. The warehouse keeps local DNS and the local scanner app. That residual is recorded on R-14 and R-19. A second tunnel is a later design, not a prefix I have allocated.
