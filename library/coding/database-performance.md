---
name: database-performance
group: database-data-engineering
description: "Diagnoses and tunes slow queries and database workloads using execution plans, wait statistics, indexing and statistics. Pick it for slow SQL, lock waits or high I/O."
keywords_th: ["query ช้า", "ปรับจูนฐานข้อมูล", "สร้าง index", "execution plan", "deadlock", "ฐานข้อมูลหน่วง", "วิเคราะห์ช้า", "CPU สูง"]
keywords_en: ["slow query", "execution plan", "missing index", "wait stats", "lock contention", "EXPLAIN ANALYZE", "query store", "table scan"]
related: ["sql-optimizer", "performance-optimization", "postgresql-specialist", "mssql-specialist"]
defers_to: ["diagnose"]
---
# database-performance

## When to use
- A named query or report exceeds its time target and the cause is unknown.
- Load or ETL jobs slow down as tables grow, with signs of scans, spills or blocking.
- An index or statistics change is proposed and its effect and write cost must be measured.

## When NOT to use
- Rewriting a single SQL statement without any workload context: use `sql-optimizer`.
- Application or web-tier latency with no database evidence: use `performance-optimization`.

## Procedure
1. Confirm the DBMS, version and environment. Work on DEV or a copy; no write or index change on production unless explicitly instructed.
2. Capture the baseline: run the query at least 4 times on the same data and record mean, standard deviation and n. If the spread exceeds the improvement sought, stop and report.
3. Get the real plan (PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`, SQL Server actual execution plan with `SET STATISTICS IO, TIME ON`). Compare estimated and actual rows to spot stale statistics.
4. Check waits and blocking (wait statistics, Query Store or `pg_stat_statements`, if enabled).
5. Find the cause: missing or non-sargable predicate, implicit type conversion, key lookups, parameter sniffing, oversized sort or hash spill.
6. Propose one change at a time: index (key order, INCLUDE columns), statistics update, rewrite or partitioning. Estimate the write and storage cost.
7. Re-measure with the same method and compare.

## Output
A report with baseline and after figures (mean, sd, n), the plan evidence, the change as a reviewable SQL script, and a rollback statement.

## Verify
- The result set is identical before and after (row count plus a checksum).
- Improvement exceeds run-to-run spread over at least 4 runs.
- Insert and update timings on the affected table did not regress.
