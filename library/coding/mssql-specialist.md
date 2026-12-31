---
name: mssql-specialist
group: database-data-engineering
description: "Administer and tune Microsoft SQL Server: execution plans, Query Store, DMVs, wait stats, deadlock analysis, isolation levels, tempdb, index and backup checks."
keywords_th: ["SQL Server", "จูนความเร็ว MSSQL", "แก้ deadlock", "อ่าน execution plan", "wait stats", "ตรวจ index SQL Server"]
keywords_en: ["T-SQL tuning", "Query Store", "sys.dm_exec_query_stats", "parameter sniffing", "deadlock graph", "RCSI", "missing index DMV", "DBCC CHECKDB"]
related: ["sql-optimizer", "database-performance", "database-backup", "schema-conversion"]
---
# mssql-specialist

## When to use
- A T-SQL query or stored procedure became slow after a data change or upgrade.
- Blocking, deadlocks or tempdb contention are reported on SQL Server.
- Reviewing indexes, backups and integrity checks on an instance.

## When NOT to use
- Generic query writing with no SQL Server-specific diagnosis: use `sql-query-builder`.
- Moving SQL Server DDL to another engine: use `schema-conversion`.

## Procedure
1. Confirm version, edition, compatibility level and whether the target is production; use read-only diagnostics there.
2. Capture the actual execution plan; compare estimated and actual rows, and look for scans, key lookups, spills and implicit conversions (type mismatch such as varchar vs nvarchar).
3. Run SET STATISTICS IO, TIME ON and note logical reads per table.
4. Read Query Store or sys.dm_exec_query_stats to find the top queries by duration and reads, and check for plan regressions.
5. Suspect parameter sniffing when one plan fits some parameters badly; compare plans for different values before choosing a hint or recompile.
6. Review sys.dm_db_index_usage_stats and the missing-index DMVs as hints only; weigh write cost and duplicate indexes.
7. For blocking, check sys.dm_os_wait_stats, sys.dm_tran_locks and the deadlock graph from the system_health Extended Events session; consider READ_COMMITTED_SNAPSHOT.
8. Check last good backup, RESTORE VERIFYONLY and the last DBCC CHECKDB result.

## Output
- Diagnosis with plan excerpts and the queries used.
- Proposed index or code changes, with rollback steps.
- Findings on backup and integrity status.

## Verify
- Logical reads and duration drop after the change, measured over several runs.
- Results of the rewritten query equal the original on the same data.
- New indexes do not add unacceptable cost to the key write paths.
