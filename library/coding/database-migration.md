---
name: database-migration
group: database-data-engineering
description: "Plan and verify a schema or data migration between versions or systems with dry run, row-count and checksum reconciliation, and rollback. Pick it for moves or schema changes on live data."
keywords_th: ["ย้ายฐานข้อมูล", "migrate ข้อมูล", "เปลี่ยน schema", "ย้ายข้อมูลข้ามระบบ", "ตรวจนับแถว", "แผนย้อนกลับ", "migration script"]
keywords_en: ["schema migration", "data migration", "expand contract", "cutover", "reconciliation", "rollback script", "zero downtime"]
related: ["schema-conversion", "database-backup", "database-restore", "change-data-capture"]
---
# database-migration

## When to use
- Moving data from one database or engine to another with column mapping and type changes.
- Applying a schema change (add or drop columns, split tables) to a table that is in use.
- Planning a cutover window with a tested rollback.

## When NOT to use
- Only converting DDL between dialects: use `schema-conversion`.
- Only taking or restoring backups: use `database-backup`.

## Procedure
1. Inventory source and target: engine versions, tables, row counts, sizes, keys, triggers, and dependent applications. Confirm what must be confirmed with the user rather than assuming.
2. Build a column-level mapping (source type, target type, transform, default for NULL). Flag lossy conversions such as truncation, precision, collation and time zone.
3. Take and verify a backup first, and confirm a restore path exists.
4. Use versioned, repeatable migration scripts. For live tables prefer expand/contract: add the new structure, dual-write or backfill in batches, switch reads, then remove the old structure later.
5. Estimate lock duration and batch size. Check long-running transactions and replication lag before starting.
6. Rehearse on a copy with production-like volume. Record timings and errors.
7. Reconcile after load: row counts per table, SUM or hash checksums on key columns, NULL counts, FK orphans, and sampled row-by-row comparison.
8. Write the rollback steps and the go/no-go criteria. Do not run destructive steps (DROP, DELETE) on real data without explicit approval.

## Output
Mapping document, ordered migration and rollback scripts, rehearsal timing log, and a reconciliation report.

## Verify
- Source and target row counts and column checksums match, or each difference is explained.
- No orphaned foreign keys and no unexpected NULLs in NOT NULL targets.
- The rollback was tested on the rehearsal copy.
