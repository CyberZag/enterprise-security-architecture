Lab design, not production.

# ADR-003: Password hash sync

## Status

Accepted for the target tenant. Not built.

## Context

Hybrid identity can be federation, pass-through authentication, or password hash sync.

## Decision

Password hash sync, with Entra Connect on `aadconnect01`, a member server, administered from a PAW. The lab UPN stays `@corp.contoso.local` until I add `@contoso.example`.

## Consequences

Sign-in to the cloud does not require the WAN to be up for each authentication. The tenant holds password-hash material, which is why `aadconnect01` is treated as a tier 0 system in R-10. Federation would add a farm I do not need for this size. Pass-through authentication would make every cloud sign-in depend on an agent talking to the DC.
