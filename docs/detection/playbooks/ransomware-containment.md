Lab design, not production.

# Playbook: ransomware containment

Use this when EDR reports ransomware behavior, when a file server starts renaming files across a share, or when a backup admin session shows up next to that activity. The goal is to stop the spread, keep a copy we can restore, and avoid destroying the only evidence. This playbook does not describe how ransomware is built.

## Trigger

- UC-08
- A user report that files have turned into unreadably renamed copies
- UC-15 in the same hour as a file-server alert

## Data I pull first

| Question | Where I look |
| --- | --- |
| Which host started it | EDR |
| Which account | The logon on that host |
| Which shares are changing | The file server |
| Are backups still there | `bak01`, the immutable copy, the cabinet disk |
| Is identity involved | Tier 0 logons in the same window |

## Steps

1. Call it severity 1. Name the incident lead. Move communication off the mailbox if mail is on the same systems.
2. Isolate the reported host with EDR network containment. If EDR is not on that host, shut the access port or apply the firewall rule that drops the host's address. Prefer the port over pulling the power cord. A running host can still be examined. A powered-off host is a choice the lead makes on purpose.
3. Disable the user account that was on the host, using the compromised-account steps, unless that account is still required to restore a domain controller. The lead writes that exception down.
4. Block that host and that account at the firewall if isolation did not take. Do not block the whole office VLAN as a first move. Do block the scanner VLAN from `file01` if the file server is the one being renamed and you cannot yet tell the source.
5. Check `dc01`, `file01`, `file-hq01`, and `sql01` for the same alert before chasing laptops one by one.
6. Confirm the immutable or offline copy is still offline. If a job is mid-write to that copy, stop the job. Do not "clean up" old backups during the incident.
7. Look for backup deletion or a new backup admin. That is T1490 in the use-case list, and it changes the recovery plan.
8. Eradicate only after containment has held: remove the payload the EDR names, rebuild the host from a known image if the lead does not trust the disk, and reset credentials that were present on that host.
9. Restore from the last copy the lead accepts, into a network that is still contained, and have the business check a sample of files before the VLAN goes back to normal.
10. Record RPO as the time between the last good backup and the incident, and RTO as the time until the business could work. Those two numbers, from a real incident or a real test, replace the design targets for that system. Until then the design targets stand.

## What I do not do

I do not pay a ransom as a step. I do not restore onto a network that still has the original host online. I do not delete shadow copies or backups to "free space" during the event. I do not image over the disk if the lead still wants it.

## Evidence

```text
[host]
[account]
[time containment started, UTC]
[backup copy used, or not yet]
[business check of restored files]
```
