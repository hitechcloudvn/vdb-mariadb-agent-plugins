---
name: vdb-mariadb-ha-backup
description: Explain HiTechCloud vDB MariaDB high availability (single node, primary plus replica with automatic failover, 3-node cluster) and backup retention options (7, 14, 30 days), and what HiTechCloud manages versus what the customer remains responsible for. Use when planning uptime, disaster recovery, backups or restore drills for vDB MariaDB.
---

# vDB MariaDB: high availability and backups

## HA options (order option `high_availability`)

| Option | Use for | Notes |
|---|---|---|
| Single node | dev/test, workloads that can wait for a restore | no automatic failover |
| Primary + 1 replica | most production apps | automatic failover to the replica |
| Cluster 3 node | highest availability needs | more nodes, more resilience |

Read replicas (order option `read_replica`) scale reads; they are not a substitute for
backups — a bad `DELETE` replicates instantly.

Do not quote SLA percentages; support levels are Standard, Priority and Enterprise — tell
the user to check the product page https://hitechcloud.vn/en/vdb-mariadb/ and their
contract.

## Backups (order option `backup_retention`)

Managed backups are handled by HiTechCloud. Retention: 7 days (included), 14 days or
30 days. Each plan includes free backup storage (Starter 5 GB, Standard 100 GB,
Performance 100 GB, Enterprise 150 GB).

## Who manages what

| HiTechCloud (managed service) | Customer |
|---|---|
| Server installation, configuration and monitoring | Schema design, indexes, queries |
| Managed backups per chosen retention | Choosing retention; testing that restores meet their RPO/RTO |
| Failover for HA options | Application retry/reconnect logic after failover |
| Infrastructure, TLS-capable endpoints, VPC isolation | Accounts and privileges, IP allow list, credential rotation |
| Optional DBA service (4 h or 12 h/month) if ordered | Own logical exports for long-term archive, cross-provider copies or legal holds |

## Recommendations

1. Production → primary + replica at minimum; 14 or 30 day retention when audits or
   late-detected errors are a risk.
2. Make applications reconnect and retry idempotent transactions (failover drops
   connections).
3. Keep your own periodic logical export (`mariadb-dump --single-transaction`) for
   long-term archive, encrypted, in separate storage — see
   https://github.com/hitechcloudvn/vdb-mariadb-backup-pitr.
4. Practise a restore at least quarterly; measure time to restore.
