Lab design, not production.

# Data security

Classification is in [the asset register](../02-assets-classification-risk.md). This page is how a class is labeled, encrypted, backed up, kept, and destroyed.

## Labels

| Class | Sensitivity label | What enforces it on day one | What the tenant adds |
| --- | --- | --- | --- |
| Public | Public | The public site, if one exists, is the only place | A label that anyone can read |
| Internal | Internal | Staff share ACL. Guest has no route | A label that warns on external mail |
| Confidential | Confidential | AGDLP, encryption, DLP in test mode | Encryption with the label, and a block on external forward after tuning |
| Restricted | Restricted | Admin roles, the PAW, the vault, no copy on the scanner app | The same, plus a watermark and a logged justification where the product supports it |

I do not label a file Restricted and then leave the share open to `Role-Staff`. The label and the ACL have to match, or the label is decoration.

## Encryption in transit

| Path | Control |
| --- | --- |
| Users to the app, the portal, and SaaS | TLS 1.2 minimum. TLS 1.3 where both ends support it |
| Directory | Kerberos, LDAPS for the applications that can use it. LDAP signing and channel binding on the DCs |
| File shares | SMB encryption on the confidential shares, SMB signing everywhere |
| Syslog | TCP 6514 to the collector |
| Site-to-site and remote access | IPsec, or the lab's OpenVPN until that phase ends |
| SQL | TLS to `sql01`. The app does not use a cleartext SQL login over the tunnel |
| Azure | Private endpoints. TLS to the service |
| Cameras | HTTPS or the recorder's encrypted ingest if the camera supports it. If a camera only speaks cleartext RTSP, it still has no internet path, and I record that limit next to the camera model |

Internal certificates come from `pki01`. The DMZ name, if I publish one, uses a public certificate. I do not leave a self-signed certificate on a service a user is asked to trust by clicking through a warning.

## Encryption at rest

| Store | Control | Key |
| --- | --- | --- |
| Laptops and finance PCs | BitLocker | Recovery keys escrowed to Active Directory and to Entra. Not printed into git or into a screenshot |
| Servers | BitLocker on the data volumes, or the platform's equivalent | The same escrow |
| `sql01` | Transparent data encryption | The TDE certificate is backed up with the offline media, not only next to the database backup |
| Backup repository | The backup product's encryption | A key held with the offline process |
| Azure disks and the storage account | Platform encryption, and a customer-managed key in Key Vault if I turn that on | Key Vault, non-exportable, purge protection, private endpoint |
| Camera disks | Disk encryption on the NVR if the product supports it | Recorded with the NVR build |

## Key management

The offline root signs the issuing CA and then goes back in the cabinet, powered off. `pki01` issues to computers and users. Azure Key Vault holds application secrets and the customer-managed key if I use one. BitLocker recovery and the TDE protector are not the same store as the daily password vault, so one leaked admin tool does not unwrap every disk and the database.

I rotate the issuing CA before it expires, and I can say when that date is once the CA exists. A date I have not configured does not belong in this file.

## DLP

Two policies, both in test mode until the evidence block shows a week of matches I have read:

| Policy | Pattern | Action after tuning |
| --- | --- | --- |
| Payment card | The card-number pattern in mail and in upload from a finance PC | Block, and open a ticket. The hosted page is still the primary control |
| Confidential label | A labeled file leaving the tenant or moving to personal mail | Block external transfer |

A photo of a screen is outside DLP. That limit is in R-17 so I do not describe DLP as complete.

## Backups, 3-2-1-1-0

| Copy | Medium | Where | Who can delete it |
| --- | --- | --- | --- |
| The live system | Disk on the server or the array | Data center or the warehouse server room | The admin of that system |
| The backup job | Disk repository on `bak01` | Backup VLAN | The backup operators |
| A second media type | Object storage, or a disk that is not the repository | Private endpoint `10.50.3.0/24`, or a different disk shelf | An identity that is not the backup server's daily account |
| One offline or immutable | Object lock, or a disk in the cabinet that is not mounted | The cabinet | A person who badges into the room and signs the sheet |
| Zero errors on restore | A test, not a copy | The validation plan | The test fails closed: a failed restore is a finding, not a quiet success |

Warehouse jobs flow from `bak-tor` to `bak01` on the backup-agent port. If the tunnel is down, the warehouse keeps its local job and catches up later. I record how many local copies `bak-tor` holds once the product is installed.

Design targets for recovery, which are the numbers I would take to the business. They are not measured times:

| System | RPO target | RTO target | Why |
| --- | --- | --- | --- |
| One HQ domain controller | 0, the other DC is up | 4 hours to rebuild the failed node | `dc02` covers sign-in |
| Both HQ domain controllers | 15 minutes | 8 hours | Restore from backup. This is a bad day |
| File shares | 1 hour | 8 hours | People can wait a working day. The floor cannot wait a week |
| Scanner app and `sql01` | 15 minutes | 4 hours | The floor stops writing inventory when SQL is down |
| Mail | The tenant's recycle and retention | 4 hours to restore access | Exchange Online holds the mailbox. I still want a documented admin path |

## Retention

These are design defaults. A business owner or a lawyer confirms them before they are a policy. I would rather mark them as defaults than invent a legal hold period.

| Data | Class | Default | Then |
| --- | --- | --- | --- |
| Identity and access logs | Confidential | 1 year | Delete or archive per the schedule |
| Firewall and guest logs | Internal | 90 days hot | Drop |
| Camera footage | Confidential | 30 days on the NVR | Overwrite |
| File backup | Confidential | 30 daily, 12 monthly | One yearly set if the business asks, otherwise stop |
| Employee files | Confidential, personal information | The HR schedule | The schedule wins over this table |
| Mail | Confidential | The Exchange Online policy I set when the tenant exists | A litigation hold is a ticket, not a permanent default |
| Badge events | Confidential | 1 year | Same as access logs |
| Payment data | Restricted | Not stored | A card number found in a mailbox is a ticket, not a retention category |

## Disposal

I use the outcomes in NIST SP 800-88: clear, purge, or destroy.

| Media | Outcome |
| --- | --- |
| A laptop leaving the company | Crypto-erase with BitLocker key destruction, then a check that the drive no longer unlocks |
| A server disk that held Restricted data | Purge, or destroy if the drive failed and cannot be purged |
| Paper | Cross-cut, then the office shredding bin |
| A badge | Disable in `acs01`, then destroy the card |
| A certificate | Revoke, publish the CRL, remove the template enrollment |
| An account | Disable first, so the device is not the only control while it waits to be wiped |
| A secret in Key Vault | Disable, then purge after the retention the vault is configured for. Purge protection means I cannot do that in a panic, which is the point |

The disposal record has a date, an asset tag, a person, and the outcome. The evidence block is that record. I do not put a recovery key in it.

## Evidence

```text
[BitLocker escrow check on one lab PC]
[restore test date, system, result]
```
