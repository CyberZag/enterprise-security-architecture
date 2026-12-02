Lab design, not production.

# ADR-004: Hosted payment page

## Status

Accepted.

## Context

The company takes card payments. Storing the PAN would pull the database, the backups, and the warehouse app into a much larger PCI DSS scope.

## Decision

The customer enters the card number on the provider's page. Contoso stores an order and a provider reference. Finance workstations are still a separate VLAN, and DLP watches for a card-number pattern, because a person can type the number into the wrong box.

## Consequences

This is a scope decision, not an Attestation of Compliance. If a later project stores a PAN, the scope statement in the compliance document is void and the design stops until it is redone.
