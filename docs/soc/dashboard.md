Lab design, not production.

# Security operations dashboard

The panels below are the ones I would put on a wall for this design. A KPI here is a definition. It becomes a number only after a workspace or a lab collector has data, and that number goes in an evidence block. The [HTML page](dashboard.html) uses sample figures so the layout can be reviewed. The banner on that page says SAMPLE DATA. Those figures are not from a tenant, a sensor, or a lab run.

The queries are in [kql/](kql/). The Sentinel workbook is [sentinel-workbook.json](sentinel-workbook.json). The Wazuh / Kibana file is [wazuh-dashboard.ndjson](wazuh-dashboard.ndjson), and it is a sample saved-object layout, not an export from a cluster I am running.

## Panels

| Panel | Definition | Query |
| --- | --- | --- |
| Alerts by severity | Count of `SecurityAlert` rows in the selected window, grouped by `AlertSeverity` | [alerts-by-severity.kql](kql/alerts-by-severity.kql) |
| MITRE mapping | Count of alerts by the first tactic on the alert. This is not a coverage percentage | [mitre-tactics.kql](kql/mitre-tactics.kql) |
| Top talkers | Sum of received bytes by source from `CommonSecurityLog`, which is the CEF table the firewall connector uses | [top-talkers.kql](kql/top-talkers.kql) |
| Failed Windows logons | Event 4625, by account and source | [failed-logons-windows.kql](kql/failed-logons-windows.kql) |
| Failed cloud sign-ins | `SigninLogs` where `ResultType` is not 0 | [failed-signins-entra.kql](kql/failed-signins-entra.kql) |
| EDR status | Latest `DeviceInfo` row per device, by onboarding and sensor health | [edr-status.kql](kql/edr-status.kql) |
| Patch and vulnerability age | Vulnerabilities that name a recommended update, bucketed by age. Not a compliance percentage | [vuln-aging.kql](kql/vuln-aging.kql) |
| Backup status | Last row per job in the custom table `BackupJob_CL` | [backup-status.kql](kql/backup-status.kql) |

## How I would read them

Severity 1 alerts are the IR plan, not a chart to admire. A spike in 4625 across many accounts is UC-01. A firewall source in the guest or scanner range showing up as a top talker toward `10.30.0.0/16` is UC-10 and means a rule is wrong or missing. EDR "not onboarded" on a managed PC is UC-16. A backup job whose last status is failed, twice, is UC-15.

`BackupJob_CL` is the table I would create from the backup product. The `_CL` suffix and the `_s` suffixes are the custom-log convention in Log Analytics. The table does not exist until that connector is built.

## Workbook

The JSON uses workbook schema `Notebook/1.0`. The fallback resource ID is a nil subscription GUID so it is obvious the file is not bound to a real workspace:

`/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-sec-canadacentral/providers/Microsoft.OperationalInsights/workspaces/law-contoso-design`

Importing it into a real workspace means replacing that resource ID. I would do that in the portal, not by pretending this file already points at one.

## Lab path

On Wazuh or Kibana the same panels exist as saved objects in the NDJSON file. The titles say SAMPLE. I import that file only into a lab cluster, and I replace the sample visualization with the index the collector actually uses.

## Evidence

```text
[workbook imported, resource ID redacted to the subscription only if I ever paste it]
[a query result from my own workspace or lab]
```
