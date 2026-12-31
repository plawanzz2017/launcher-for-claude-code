---
name: db2-specialist
group: database-data-engineering
description: "Administer and tune IBM Db2 (LUW; confirm z/OS or i): catalog queries, EXPLAIN, RUNSTATS/REORG, isolation levels, locking SQLCODEs, db2look/db2move extracts."
keywords_th: ["ฐานข้อมูล DB2", "จูน DB2", "แก้ deadlock DB2", "ดึง DDL จาก DB2", "RUNSTATS REORG", "ตรวจ SQLCODE"]
keywords_en: ["Db2 LUW", "db2look", "db2move", "db2expln", "SYSCAT catalog", "MON_GET_TABLE", "lock timeout SQL0911", "isolation level"]
related: ["sql-optimizer", "database-performance", "schema-conversion"]
---
# db2-specialist

## When to use
- Inspecting a Db2 database's tables, columns, indexes and packages via the SYSCAT views.
- Investigating slow SQL, lock waits or deadlocks on Db2.
- Extracting DDL and data from Db2 for migration to another engine.

## When NOT to use
- Converting the schema to another engine: use `schema-conversion`.

## Procedure
1. Confirm the platform (LUW, z/OS or i), version, code page and connection method; syntax and tools differ.
2. Read metadata from SYSCAT.TABLES, SYSCAT.COLUMNS, SYSCAT.INDEXES and SYSCAT.REFERENCES with read-only queries.
3. Extract DDL with db2look and, for LUW bulk export, db2move or EXPORT; keep outputs in a scratch directory.
4. For a slow statement, run EXPLAIN or db2expln and look for table scans, sort overflow and cardinality estimates far from actual.
5. Check statistics age (SYSCAT.TABLES.STATS_TIME); recommend RUNSTATS and, where MON_GET_TABLE shows overflow records, REORG, to be run by the DBA.
6. For locking, read the SQLCODE/SQLSTATE: -911 (rollback by deadlock or timeout, reason code distinguishes them) and -904 (resource unavailable). Inspect db2pd or MON_GET_LOCKS output.
7. State the isolation level used (UR, CS, RS, RR) and whether dirty reads are acceptable for the task.
8. Use FETCH FIRST n ROWS ONLY when sampling.

## Output
- Findings with the exact catalog queries and plan excerpts used.
- Recommended DDL or maintenance commands, marked for DBA execution.
- Extracted DDL file if requested.

## Verify
- Platform and version are stated and the commands are valid for them.
- Plan comparison shows an actual change (scan to index access, lower cost) after the proposed fix.
- Any data extract has the same row count as a COUNT(*) on the source table.
