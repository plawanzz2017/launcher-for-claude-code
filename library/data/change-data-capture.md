---
name: change-data-capture
group: database-data-engineering
description: "Set up log-based change data capture from SQL Server, PostgreSQL, MySQL or DB2 into a target: initial snapshot, ordered apply, deletes, lag monitoring and recovery."
keywords_th: ["จับการเปลี่ยนแปลงข้อมูล", "CDC", "ซิงค์ข้อมูลแบบเรียลไทม์", "อ่าน transaction log", "binlog", "ซิงค์เฉพาะที่เปลี่ยน"]
keywords_en: ["Debezium", "logical decoding", "binlog", "replication slot", "incremental sync", "LSN offset", "upsert delete tombstone"]
related: ["database-replication", "etl-pipeline", "data-lakehouse", "database-migration"]
---
# change-data-capture

## When to use
- Keeping a reporting database or lakehouse in near-real-time sync with an OLTP source.
- Replacing full-table nightly reloads with incremental capture.
- Diagnosing missed deletes or growing lag in an existing capture pipeline.

## When NOT to use
- Full copy of a database to an identical replica: use `database-replication`.
- One-off bulk load with no ongoing changes: use `etl-pipeline`.

## Procedure
1. Confirm the source engine and version, and whether the DBA permits log-level settings; capture needs source configuration changes.
2. Pick the mechanism per engine: PostgreSQL logical decoding (wal_level=logical, replication slot), MySQL binlog with binlog_format=ROW, SQL Server CDC (sys.sp_cdc_enable_table), DB2 log-based replication (confirm product and licence).
3. Confirm each captured table has a primary key; if not, define a surrogate or stop.
4. Take the initial snapshot and record the log position (LSN or binlog file/offset) at its start; begin streaming from that position so no change falls in the gap.
5. Apply events in commit order per key as idempotent upserts; treat delete events as deletes or soft-delete flags explicitly.
6. Store offsets durably and commit them only after the target write succeeds.
7. Monitor lag and source log retention; an unused PostgreSQL slot makes WAL grow until the disk fills.
8. Document the re-snapshot procedure for when the offset is lost or the schema changes.

## Output
- Source configuration steps and capture config.
- Target apply logic and offset storage design.
- Lag alert thresholds and a recovery runbook.

## Verify
- Source and target row counts and per-table checksums match after a quiet period.
- An insert, update and delete on the source each appear correctly in the target.
- Restarting the consumer mid-stream causes no duplicates or lost events.
