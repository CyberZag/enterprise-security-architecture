Lab design, not production.

# ADR-002: The firewall sits between the office and the data center

## Status

Accepted.

## Context

The office and the data center are in one building. It is tempting to let `core-hq` and `core-dc` route to each other and to put the firewall only on the internet edge.

## Decision

The cores do not peer. Each defaults to the HQ firewall pair. Office-to-SQL, office-to-OOB, and office-to-PAW are firewall decisions. Storage has no gateway at all.

## Consequences

East-west between the two rooms is visible on the firewall. A cable failure between a core and the firewall is an outage for that room's path to everything else. I accept that in a single-room building rather than hide the data center behind a routed core with a wide ACL I will forget to maintain.
