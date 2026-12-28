---
name: vdb-mariadb-sizing
description: Pick a HiTechCloud vDB MariaDB plan (Starter, Standard, Performance, Enterprise) and order options for a workload. Use when the user asks which vDB MariaDB plan, instance size, storage, read replicas or HA level fits their application. Never quotes prices; links to the product page.
---

# vDB MariaDB sizing

vDB MariaDB is HiTechCloud's managed MariaDB service, ordered in the customer portal
(https://my.hitechcloud.vn). Product page: https://hitechcloud.vn/en/vdb-mariadb/
(Vietnamese: https://hitechcloud.vn/vdb-mariadb/).

**Never state prices.** Say: "see current prices on the product page" and link it.

## Plans

| Plan | Instance class | vCPU | RAM | Free backup storage |
|---|---|---|---|---|
| Starter | db.ins.s-general-1x2 | 1 | 2 GB | 5 GB |
| Standard | db.ins.s1-standard-4x16 | 4 | 16 GB | 100 GB |
| Performance | db.ins.s1-standard-8x32 | 8 | 32 GB | 100 GB |
| Enterprise | db.ins.s1-highmem-16x128 | 16 | 128 GB | 150 GB |

CPU, RAM and storage can be upgraded independently later, so start with the smallest plan
that fits and grow.

## Order options (same on every plan)

- Region: Hà Nội (Tier III DC), TP. Hồ Chí Minh – VNG Data Center (Tier III),
  TP. Hồ Chí Minh – Tân Thuận (TTEPZ). Choose the region closest to the application servers.
- Engine version: MariaDB 11.8 LTS, 11.4 LTS or 10.11 LTS (11.8 for MariaDB Vector).
  11.8 LTS is selectable in the order form and API (11.4 is the default).
- High availability: single node; primary + 1 replica (automatic failover); 3-node cluster.
- Backup retention: 7 days (included), 14 days, 30 days.
- Extra NVMe storage (GB), read replicas (count), private VPC connection (no charge),
  optional DBA service (monitoring & query tuning 4 h/month, or dedicated DBA 12 h/month),
  support level (Standard, Priority, Enterprise — do not quote SLA percentages),
  IP allow list and initial database name.

## How to size

1. Ask for: data size today and in 12 months, peak queries/second and read/write ratio,
   concurrent connections, latency target, uptime requirement, recovery point needs.
2. Memory first: aim for the hot working set (frequently read tables + indexes) to fit in
   the InnoDB buffer pool, roughly 60–70 % of RAM.
   - Hot set under ~1 GB, dev/test or small sites → Starter.
   - Hot set up to ~10 GB, typical production web/SaaS → Standard.
   - Hot set up to ~20 GB, or heavy concurrency/reporting → Performance.
   - Very large hot set, many connections, memory-heavy analytics → Enterprise.
3. CPU: count concurrently *running* queries, not connections. Use a connection pool.
4. Storage: data + indexes + binary logs + growth headroom (≥ 30 %); add extra NVMe GB.
5. Reads dominate (> 80 %) and tolerate slight lag → add read replicas instead of a larger plan.
6. Uptime matters → primary + replica (automatic failover) or 3-node cluster; single node
   is for dev/test or workloads that tolerate a restore.
7. Compliance or long audits → 14 or 30 day backup retention.

## Output format

Return a short table: plan, region, version, HA, backup retention, extra storage, read
replicas, private network — with a one-line reason each, then the product page link for
prices. Mention that the order can be automated with the Terraform module
https://github.com/hitechcloudvn/vdb-mariadb-terraform (test with `ote = true` first).
