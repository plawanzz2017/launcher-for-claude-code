---
name: database-replication
group: database-data-engineering
description: "Design, configure and monitor database replication (streaming, logical, binlog/GTID, availability groups) with lag checks and failover plan. Pick it for read replicas, HA or syncing databases."
keywords_th: ["ทำ replication", "สำรองข้อมูลแบบเรียลไทม์", "read replica", "ฐานข้อมูลสำรอง", "replication lag", "failover", "sync ฐานข้อมูล"]
keywords_en: ["streaming replication", "logical replication", "replication slot", "primary standby", "binlog GTID", "high availability", "failover"]
related: ["change-data-capture", "database-backup", "disaster-recovery", "database-restore"]
---
# database-replication

## When to use
- Adding a read replica to offload reporting queries from the primary.
- Setting up a standby for high availability with a defined failover procedure.
- Replicating selected tables to another database (logical replication) for integration.

## When NOT to use
- Event-level capture feeding pipelines: use `change-data-capture`.
- Point-in-time recovery or archive copies: use `database-backup`.

## Procedure
1. Clarify the goal (read scaling, HA, migration, or data sharing) plus targets for RPO and RTO. Replication is not a backup, since a bad DELETE replicates too.
2. Confirm engine and version and the supported mode: PostgreSQL physical streaming or logical publication/subscription, MySQL binlog with GTID, SQL Server Always On or transactional replication. Verify against the vendor docs for the exact version.
3. Check prerequisites: WAL or binlog level, network path and firewall rules limited to specific port and source address, replication role with least privilege, and tables with primary keys (needed for logical replication).
4. Choose sync or async. State the data-loss window for async and the latency cost for sync.
5. Plan the initial copy (base backup or snapshot) and how the stream catches up.
6. Configure monitoring: lag in bytes and seconds (for PostgreSQL, `pg_stat_replication` and slot state), alert thresholds, and WAL retention growth caused by inactive slots.
7. Document failover and failback: promotion steps, application connection switching, and split-brain prevention.
8. Test: write on the primary, read on the replica, then perform a controlled failover on a non-production system.

## Output
Replication topology diagram, configuration changes, monitoring queries with alert thresholds, and a tested failover runbook.

## Verify
- Row counts and checksums of sampled tables match between primary and replica.
- Lag stays under the agreed threshold under a realistic write load.
- Disk usage from retained WAL or binlogs is bounded, with no stuck slot.
