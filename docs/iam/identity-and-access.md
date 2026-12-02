Lab design, not production.

# Identity and access

The directory design, hardening, password settings, and lifecycle notes are in the [directory lab docs](https://github.com/CyberZag/windows-domain-helpdesk-lab/tree/cursor/windows-domain-helpdesk-lab-503c/docs): `directory-design.md`, `ad-hardening.md`, `group-policy.md`, and `lifecycle.md`. This page is how that directory sits in the wider design, including Entra ID, badges, and remote access.

The domain is `corp.contoso.local`. The NetBIOS name is `CORP`. The lab UPN suffix is `@corp.contoso.local`. A routable suffix, `@contoso.example`, is the one I would add before a real sync. `example` is reserved by [RFC 2606](https://www.rfc-editor.org/info/rfc2606). I do not claim a tenant, and I do not put a tenant name here as if I had registered it.

## Where the domain controllers are

| Name | Address | Job |
| --- | --- | --- |
| `dc01` | `10.20.20.10` | TOR domain controller, PDC emulator, DNS, and DHCP. VLAN 20 on `10.20.0.0/16`. This is the `dc01` both labs use |
| `dc02` | `10.30.20.11` | Second writable DC in the data center, VLAN 20 on `10.30.0.0/16` |
| `aadconnect01` | `10.30.20.20` | Entra Connect. A member server. Not a domain controller |

Domain controllers stay in the built-in Domain Controllers container. I do not move them under a site OU. A help-desk ACL on a site OU must never reset a domain controller.

Ottawa exists as an OU so the lab has a second site object. It has no domain controller.

## OU shape

I keep the lab tree. TOR is the warehouse site. I do not add a second site code for it.

```text
corp.contoso.local
└── OU=Corp
    ├── OU=Admin
    │   ├── OU=Tier0
    │   ├── OU=Tier1
    │   └── OU=Tier2
    ├── OU=Service
    │   ├── OU=gMSA
    │   └── OU=Users
    ├── OU=Groups
    │   ├── OU=Roles
    │   └── OU=Resources
    └── OU=Sites
        ├── OU=TOR
        └── OU=OTT
```

Each site has users by department, computers, servers, and a disabled OU. Admin accounts and service accounts are not under the site. The lab's department OUs are Helpdesk, Finance, and Staff. Floor accounts at TOR go in a Warehouse department under that site, and the new-hire path adds `Role-Warehouse` the same way the lab adds `Role-Helpdesk`, `Role-Finance`, or `Role-Staff`. The user goes in the role group. The role group goes in the resource group. The warehouse lab's simpler groups (`Office-Users`, `Warehouse-Users`, `IT-Admins`, `VPN-Users`) are the single-site stand-in until those role groups exist. Services use a gMSA. Workstation local admin passwords use LAPS, linked to workstation OUs, not to domain controllers.

## Tiered administration

| Tier | Account suffix | May administer | Must not be used for |
| --- | --- | --- | --- |
| 0 | `.t0` | Domain controllers, the Admin OU, domain Group Policy, Entra Connect, the CA | Mail, a workstation, a file share |
| 1 | `.t1` | Member servers, from `jump01` | Domain controllers, a daily workstation |
| 2 | `.t2` | Workstations and standard-user support | Domain controllers, member-server admin rights |

`a.okonkwo` is a daily account in the lab. `a.okonkwo.t2` is the help-desk admin. I do not put the daily account in `Role-ServiceDesk`. Help desk resets passwords through an ACL on the site user OUs: reset password, `pwdLastSet`, and `lockoutTime`. The lab script refuses the Admin, Service, and Tier0 OUs. That refusal stays.

Tier 0 and tier 1 accounts go in Protected Users. Break-glass accounts `bg-01` and `bg-02` are Domain Admins, they are not in Protected Users, and they are not used for the day's tickets. Their passwords are not in git.

## PAM and just-in-time access

What the lab implements today is separate accounts and delegation. That removes standing domain admin from the daily account and from help desk. It does not make tier 0 membership time-bound.

The target adds time-bound elevation:

| Plane | Mechanism |
| --- | --- |
| Entra ID and Azure | Privileged Identity Management. Global Administrator, Privileged Role Administrator, and Security Administrator are eligible, not permanent, on the cloud admin account. The daily account has no directory role |
| On-premises tier 0 | A checkout into `Role-Tier0-Admins` that expires. The product class is a PAM vault (CyberArk or Delinea are the usual examples) or a ticketed, time-bound group change I can demonstrate with a start and an end in the log |
| On-premises tier 1 | Sign-in to `jump01` with the `.t1` account. No permanent local administrator on the servers beyond LAPS |
| Break-glass | Permanent, excluded from the MFA policy that would lock the tenant out, and any sign-in is a severity-1 alert |

I do not pretend the lab already has a PAM vault. The roadmap phase for JIT is after the tiered accounts exist and I can see the difference in the logs.

## MFA and conditional access

Design policies, named so I can build them when a tenant exists:

| Policy | Who | Requirement |
| --- | --- | --- |
| CA-MFA-All-Users | All users | MFA. The two break-glass accounts are excluded and alerted |
| CA-Block-Legacy-Auth | All users | Block legacy authentication |
| CA-Admin-Phishing-Resistant | Directory roles and the tier 0 / tier 1 groups | A phishing-resistant method. FIDO2 or a certificate. An authenticator app is the starting point for standard users, and it is not the end state for admins |
| CA-Finance-Compliant-Device | Finance role | A compliant or hybrid-joined device, plus MFA |
| CA-High-Risk-Block | Sign-ins the tenant marks high risk | Block, then the compromised-account playbook |

SMS is not the only factor for an admin. Named locations for the HQ and warehouse public addresses are the documentation labels `203.0.113.10` and `203.0.113.20`, replaced by the real addresses if a circuit is ever ordered. I do not hard-block "outside Canada" until I know where staff actually sign in. Sign-in risk is the control I would turn on first.

## RBAC

On premises I use AGDLP. Accounts go in global role groups. Role groups go in domain local resource groups. A person does not appear on an NTFS ACL. The lab already nests `Role-Helpdesk`, `Role-Finance`, and `Role-Staff` that way. `Role-VPN` is the group the VPN and the ZTNA policy both check. Membership is a ticket, not a side request in chat.

In Azure, RBAC is on the resource group, not on a subscription-wide Owner assignment for a daily account. The hub and the spoke are separate resource groups. The PAW's cloud admin is eligible for the network and security roles through PIM.

## Joiner, mover, leaver

The lab scripts cover the directory steps: `New-LabUser.ps1`, `Move-LabUser.ps1`, `Disable-LabLeaver.ps1`. The rest of the checklist is manual until I automate it, and I still want it written down.

| Step | Joiner | Mover | Leaver |
| --- | --- | --- | --- |
| Directory account and role group | Create in the site OU. Password change at next logon | Move OU. Swap role groups | Disable, remove extra groups, move to the Disabled OU |
| Home drive and share | The lab home-drive script | Confirm the old share is gone | Remove the ACL by removing the role group |
| Mail and MFA | License and register MFA before the first day of remote work | Review the mailbox rules if the role changed a lot | Block sign-in in Entra. Revoke sessions |
| VPN or ZTNA | Add `Role-VPN` only if the job needs it | Remove it if the new job does not | Remove the same day |
| Badge | Create against `employeeID` | Update the door group | Disable the badge the same day |
| Handheld or laptop | Record the asset | Swap the asset if the site changed | Collect the device. Wipe it with the disposal procedure |
| Finance | Only if the role group is finance | Remove finance if they left the team | Remove the same day, and review the last share access if the ticket says so |

Access reviews: role groups that grant finance, VPN, tier 1, and tier 2 get a review each quarter. Tier 0 gets a review each month. I record who reviewed and what they removed. An empty review with no names is not a review.

## Service accounts and passwords

| Account | Use |
| --- | --- |
| `gmsa-backup`, `gmsa-sql`, `gmsa-app`, `gmsa-wms` | Preferred. No password I type |
| `svc-wms` | The warehouse lab's scanner account, until the app can use `gmsa-wms`. Not a domain admin. Interactive logon denied |
| `svc-entra` | Only if the Entra Connect version I install cannot use a virtual service account or a gMSA. Interactive logon denied. Password not in git |

The domain password policy, from the lab, linked at the domain root: length 14, complexity on, history 24, maximum age 90 days, minimum age 1 day, lockout at 5, lockout duration 15 minutes, observation window 15 minutes. Admin accounts use the fine-grained policy `PSO-Admins`: length 16, history 24, maximum age 60 days, the same lockout, no reversible encryption. I would rather staff use a passphrase they can remember than a short password they rotate onto a sticky note. Length is the setting I will defend. I do not store a sample password in this repo.

LM hashes stay off. Kerberos is AES. NTLM is restricted to v2 and then removed where a capture shows nothing still needs it. The lab's note on 4776 is the way I decide.

## Badge and physical access

The badge system is not Active Directory. `acs01` has its own database. The join key is `employeeID` on the user object and the same identifier in the badge record. A lost badge is a disable in the panel and a replacement card, not a reuse of the old number on the same day.

Door groups I want on the panel:

| Group | Doors |
| --- | --- |
| Staff HQ | Main office entries during scheduled hours |
| Staff WH | Warehouse staff door and the office inside the warehouse |
| Dock | Dock pedestrian door, not the server room |
| Data center | The data center door. A small group. Tier 0 and the facilities role |
| Cabinet | The offline-media cabinet, if the panel can do a second group. Otherwise a logged key |

Cameras see the doors. They are not the access decision. The access decision is the controller. Camera VLAN and badge VLAN do not talk to each other. Both talk upward to their own server, and both send logs to the collector.

A fire-alarm release is a life-safety function. I do not design a badge rule that keeps people inside a room. The door's fail state follows the building code, and I record what the door actually does. I do not guess it from a product sheet.

## Evidence

```text
[dsacls of the site Users OU]
[PIM eligible assignment, when a tenant exists]
[badge disable recorded on a leaver ticket]
```
