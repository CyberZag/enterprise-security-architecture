Lab design, not production.

# Playbook: compromised account

Use this when a password was submitted to a phishing page, when a sign-in is confirmed stolen, or when a mailbox starts forwarding mail the user did not create. Break-glass accounts are in scope and are severity 1 even if the sign-in might be legitimate.

## Trigger

- UC-01 followed by a success
- UC-06 when the user entered a password
- UC-07 inbox forwarding
- UC-12 break-glass or an unexpected PIM activation
- A user who says their mail is sending things they did not write

## Data I pull first

| Question | Where I look |
| --- | --- |
| Which account | The directory and Entra |
| From where | Sign-in logs, 4624, the source address |
| What the account can do | Group membership, not a guess from the job title |
| Mailbox changes | Inbox rules, forwarding, delegates |
| MFA changes | Whether a new method was added |
| Device | Whether the endpoint is one we manage |

## Steps

1. Set the severity. A daily account is severity 2 unless it is finance or it has a privileged group, which makes it severity 1. Tier 0 or break-glass is severity 1.
2. Revoke the cloud sessions and disable sign-in if the account is still being used by the attacker. For a tier 0 account, reset the credential from a PAW and consider the directory at risk until the lead says otherwise.
3. Reset the password. The user sets a new passphrase at next logon. I do not email the new password to the same mailbox.
4. Remove inbox rules and forwarding the user does not recognize. Record the rule before deleting it.
5. Remove MFA methods the user does not recognize. Re-register a method the user does recognize.
6. If the endpoint is involved, isolate it with EDR. Collect what the lead asks for. Do not wipe it as the first step.
7. Review group changes and file access for that account over the same day. A membership in Domain Admins is UC-03 and is its own severity 1.
8. If the account is a service account, stop and identify the service before a reset takes the warehouse app down. Prefer moving that service to a gMSA after the incident, which is the R-20 plan.
9. Watch the account for the rest of the day. A second sign-in from the same source means containment did not hold.
10. Write the timeline in UTC. Say whether personal information was in the mailbox. Raise the PIPEDA notification question to the business contact. Do not send a customer notice from this playbook.

## What I do not do

I do not put the daily account into Domain Admins to "fix it faster." I do not reuse the password that was just stolen. I do not disable `bg-01` and `bg-02` in the same hour unless the lead accepts the risk of locking the tenant out. One break-glass account stays usable, and both sign-ins stay severity 1.

## Evidence

```text
[account]
[time of the bad sign-in, UTC]
[groups removed]
[whether a customer or employee record was exposed: unknown until checked]
```
