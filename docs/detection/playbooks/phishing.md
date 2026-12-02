Lab design, not production.

# Playbook: phishing

Use this when a person reports a message or when mail security flags one. The goal is to stop more people from opening it, to find out who already did, and to contain any account that submitted a password. This is a response procedure. It is not a way to build a lure.

## Trigger

- A user report
- A Defender for Office 365 detection, or the lab tool that fills that role
- A URL click alert from the mail gateway

## Data I pull first

| Question | Where I look |
| --- | --- |
| Who received it | The message trace |
| Who clicked | The URL click record, if safe links is on |
| Did anyone get prompted for a password | The user, and the sign-in log in the minutes after the click |
| Is there an attachment hash | The mail detection. I record the hash. I do not detonate a file on my daily PC |
| Are there twins of the same subject | A search of the last day of mail |

## Steps

1. Confirm the message is the one the user means. Record the sender, the subject, and the time in UTC.
2. If mail security can purge the message, purge it from the mailboxes that still have it. Record how many mailboxes the product reports. That number is a product output, and it goes in the evidence block only after a real run.
3. Block the sender and the URL at the mail gateway and at the DNS filter.
4. Ask the recipients one question: did you enter a password or approve an MFA prompt? If the answer is yes, switch to the [compromised account playbook](compromised-account.md).
5. If the answer is no and a link was clicked, check the device in EDR for the same time window. If the device looks quiet, the ticket stays a mail incident.
6. If an attachment was opened, isolate that device in EDR and let the endpoint lead look before anyone reimages it.
7. Search for the same subject and the same sender over the last day. Purge twins the same way.
8. Tell the business contact what staff should do with a similar message: report it, and do not forward it around the office.
9. Close with a timeline. Note whether MFA would have limited the damage if a password was submitted.

## What I do not do

I do not forward the message to a personal mailbox so I can "look at it later." I do not disable every recipient because one person reported the mail. I do not turn off mail for the company as the first move.

## Evidence

```text
[message id]
[purge result from the product]
[whether anyone submitted a password]
```
