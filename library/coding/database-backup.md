---
name: database-backup
group: database-data-engineering
description: "Design and verify database backups: full/differential/log schedule, RPO/RTO, encryption, retention and restore testing. Pick it when setting up or auditing a backup routine."
keywords_th: ["สำรองฐานข้อมูล", "backup database", "กำหนดรอบ backup", "ทดสอบ restore", "RPO RTO", "เก็บ backup", "ไฟล์สำรอง"]
keywords_en: ["database backup plan", "point in time recovery", "pg_dump", "transaction log backup", "backup retention", "restore test", "3-2-1 rule"]
related: ["database-restore", "disaster-recovery", "backup-strategy", "database-replication"]
---
# database-backup

## When to use
- A database has no documented backup routine, or the current one was never restore-tested.
- Choosing between full, differential, incremental and log backups to meet a given RPO and RTO.
- Auditing existing backup jobs for gaps in retention, encryption, or offsite copies.

## When NOT to use
- Actually recovering data after a failure: use `database-restore`.
- Whole-site recovery planning beyond databases: use `disaster-recovery`.

## Procedure
1. Gather RPO, RTO, data size, daily change rate, engine and version, and the available storage and network. Mark any value you do not have as needing confirmation.
2. Pick the method per engine: PostgreSQL `pg_dump` for logical and `pg_basebackup` with WAL archiving for point-in-time recovery; SQL Server `BACKUP DATABASE` and `BACKUP LOG` with the recovery model matching the RPO; MySQL logical dump or physical copy with binlogs. Confirm the exact options against the version docs.
3. Set the schedule from RPO: log backup interval must be at or under the RPO, and full plus differential cadence must fit the RTO restore chain.
4. Add integrity: SQL Server `WITH CHECKSUM` and `RESTORE VERIFYONLY`, or checksum of dump files. Record hashes in the job log.
5. Apply the 3-2-1 rule: three copies, two media types, one offsite. Encrypt backups at rest and keep keys separate from the backup store. No credentials in scripts.
6. Define retention and pruning. Propose the deletion rule only; never run retention deletes on existing backups without explicit user confirmation.
7. Schedule a restore test to a scratch server, measure real restore time against RTO, and run row-count and integrity checks (such as DBCC CHECKDB on SQL Server).
8. Add job-failure alerts and backup-age monitoring.

## Output
Backup policy table (type, frequency, retention, location, encryption), job scripts or definitions without secrets, and a restore-test report.

## Verify
- A restore test succeeded and its measured duration is within RTO.
- The newest backup age and the log chain have no gaps relative to RPO.
- Backups are stored in a separate location from the live data and are encrypted.
