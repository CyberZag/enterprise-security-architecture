Lab design, not production.

# ADR-001: Keep the warehouse lab addresses

## Status

Accepted.

## Context

The warehouse lab already uses `10.20.0.0/16`, VLAN numbers that match the third octet, `fw01`, `core01`, and a site DC at `10.20.20.10`. This architecture adds a head office and a data center.

## Decision

TOR keeps those prefixes, including the transit `10.20.1.0/30` and the lab ISP `172.16.1.0/24`. The domain controller stays `dc01` at `10.20.20.10`. VLAN 110 is the only new warehouse VLAN, and it is not in the lab base paste. The data center uses the same VLAN rule on `10.30.0.0/16`: VLAN N is `10.30.N.0/24`. `dc02` lives there. It is not a second `dc01`.

## Consequences

A reader can open both repos and find the same addresses. An HA pair at the warehouse has to widen the transit link later, because a `/30` has two usable addresses. That renumber is a phase task, not a second prefix allocated today.
