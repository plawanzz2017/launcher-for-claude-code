---
name: sql-optimizer
group: database-data-engineering
description: "Diagnose and speed up slow SQL using execution plans, row estimates, sargability and index changes, with before/after measurements. Pick it when a specific query is slow."
keywords_th: ["query ช้า", "ปรับแต่ง SQL", "execution plan", "สร้าง index", "เพิ่มความเร็ว query", "full table scan", "tuning"]
keywords_en: ["slow query", "EXPLAIN ANALYZE", "query plan", "index tuning", "sargable", "table scan", "statistics IO"]
related: ["database-performance", "sql-query-builder", "postgresql-specialist", "mssql-specialist"]
---
# sql-optimizer

## When to use
- A named query exceeds its time budget or is the top consumer in the slow query log.
- A report that was fast has degraded as the table grew.
- Deciding whether a proposed index is worth its write cost.

## When NOT to use
- Writing a new query from scratch: use `sql-query-builder`.
- Server-wide capacity, memory or I/O problems: use `database-performance`.

## Procedure
1. Capture the exact query, parameters, engine version and table sizes. Run diagnostics against a copy or DEV, not production writes.
2. Get the actual plan: PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`; SQL Server actual execution plan with `SET STATISTICS IO, TIME ON`. Confirm the equivalent for other engines.
3. Compare estimated versus actual rows per operator. Large gaps point to stale statistics or correlated predicates.
4. Look for scans on large tables, key lookups, sorts or hash spills, nested loops over big inputs, and implicit type conversions.
5. Fix sargability: no functions on indexed columns in WHERE, matching data types, avoid leading-wildcard LIKE, and replace OR chains where possible.
6. Propose indexes (key column order by equality then range, INCLUDE columns for covering) and state the write overhead and storage cost.
7. Rewrite only where results stay identical, such as EXISTS in place of IN or pre-aggregating before a join.
8. Measure before and after at least 4 runs each with a warm cache, and report mean and standard deviation. If the spread exceeds the gain, say so.

## Output
Before/after plan summaries, the changed SQL or DDL for the index, measured timings (mean, sd, n), and the trade-offs.

## Verify
- The optimized query returns identical results (row count and a checksum or EXCEPT comparison).
- Improvement exceeds run-to-run variance.
- The new index does not make other critical writes or queries slower.
