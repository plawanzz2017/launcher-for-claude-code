---
name: database-restore
group: database-data-engineering
description: "Restore a database from full, differential, log or dump backups into a safe target, with integrity checks and row-level reconciliation. Pick it to prove a backup works or recover lost data."
keywords_th: ["กู้คืนฐานข้อมูล", "restore database", "นำ backup กลับมา", "กู้ข้อมูล", "point in time recovery", "กู้คืนตาราง", "ไฟล์ bak"]
keywords_en: ["restore backup", "point-in-time recovery", "pg_restore", "RESTORE DATABASE", "bak file", "mysqldump import", "recover table"]
related: ["database-backup", "disaster-recovery", "database-migration", "database-replication"]
---
# database-restore

## When to use
- Proving a .bak, pg_dump or mysqldump file is restorable by loading it into a scratch instance.
- Point-in-time recovery after a bad UPDATE or DELETE, using a full backup plus log replay.
- Rebuilding one table from a backup into a side schema and merging only the missing rows.

## When NOT to use
- Creating or scheduling backups: use `database-backup`.
- Site-level failover planning with RTO/RPO targets: use `disaster-recovery`.

## Procedure
1. Identify engine, version, backup type (full, differential, log; custom vs plain dump) and the target. Restore into a new or scratch database. Never overwrite a live database unless the user's current message explicitly orders it.
2. Verify the file before restoring. SQL Server: `RESTORE HEADERONLY`, `FILELISTONLY`, `VERIFYONLY`. PostgreSQL: `pg_restore --list`. Compare the file hash against the recorded one.
3. Check target free space, collation, encoding, required extensions and roles. Plan file relocation (`WITH MOVE`, tablespaces).
4. Restore in order. SQL Server: full `WITH NORECOVERY`, then differential, then logs up to `STOPAT`. PostgreSQL: `pg_restore --no-owner -d`. MySQL: import with foreign key checks off, then back on.
5. Run engine integrity checks: `DBCC CHECKDB`, `CHECK TABLE`, or `ANALYZE` plus a catalog query on PostgreSQL.
6. Reconcile against the source manifest: row count per table, MAX(PK), SUM of key numeric columns, and orphan-FK queries.
7. Fix post-restore state: orphaned logins, sequence values (`setval`), identity reseed, disabled triggers or jobs.
8. Record timings and the achieved RPO and RTO.

## Output
A restore runbook with exact commands, a reconciliation table (table, source rows, restored rows, delta), integrity-check results and a timing log.

## Verify
- Row counts and key checksums match the manifest for every table, with no unexplained delta.
- Integrity check returns zero errors and no FK orphans.
- Restored data stops at the intended timestamp, with no later transactions present.
