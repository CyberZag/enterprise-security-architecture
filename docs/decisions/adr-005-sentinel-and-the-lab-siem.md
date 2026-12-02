Lab design, not production.

# ADR-005: Sentinel as the target, a lab collector as the practice path

## Status

Accepted.

## Context

I can put every detection only in a tenant I do not have yet, or only in a lab SIEM that will not be the company's system of record.

## Decision

`log01` and `log-hq01` collect. The security operations lab and Wazuh or Elastic are where I practice. Microsoft Sentinel is the target workspace, fed by the Azure Monitor Agent and the native connectors. The KQL in this repo is the query I would move across. Shuffle is the stand-in for Logic Apps until the tenant exists.

## Consequences

I maintain the use cases in one place. I do not claim either product is connected until an evidence block says so. Two sinks means I have to keep the field names honest: a custom backup table is `BackupJob_CL`, not a table I pretend ships with Sentinel.
