---
name: sql-query-builder
group: database-data-engineering
description: "Write correct, parameterized SQL (joins, CTEs, window functions, aggregates) from a business question and a known schema. Pick it when you need a new query, not tuning of an existing one."
keywords_th: ["เขียน SQL", "สร้าง query", "join ตาราง", "ดึงข้อมูลจากฐานข้อมูล", "window function", "group by", "CTE"]
keywords_en: ["write SQL query", "SELECT join", "common table expression", "window functions", "parameterized query", "aggregation", "NULL handling"]
related: ["sql-optimizer", "database-design", "mssql-specialist", "postgresql-specialist"]
---
# sql-query-builder

## When to use
- Turning a business question (for example monthly revenue per customer with ranking) into a SELECT.
- Building a report query that joins several tables with filters and aggregates.
- Writing an INSERT/UPDATE statement that must be safe and reviewable before it runs.

## When NOT to use
- The query exists and is slow: use `sql-optimizer`.
- The task is designing tables or keys: use `database-design`.

## Procedure
1. Confirm the engine and version, since syntax differs (LIMIT versus TOP, date functions, string aggregation).
2. Inspect the schema first: columns, types, keys, and nullability for every table involved. Never guess column names.
3. State the grain of the result in one sentence (one row per customer per month) before writing SQL.
4. Choose join types deliberately. Check cardinality on each join: a one-to-many join before an aggregate inflates SUM and COUNT, so aggregate in a CTE first or use COUNT(DISTINCT).
5. Handle NULLs explicitly: NULL = NULL is not true, NOT IN with NULLs returns nothing (prefer NOT EXISTS), and COALESCE for defaults.
6. Use window functions (ROW_NUMBER, RANK, SUM OVER with a frame) for ranking and running totals. Specify ORDER BY and the frame.
7. Use bind parameters, never string concatenation of user input.
8. For write statements, first run the equivalent SELECT and report the affected row count. Do not run writes against production without explicit instruction.

## Output
The SQL text with comments, a list of assumptions (grain, filters, time zone), and a few sample result rows or the expected shape.

## Verify
- Row count at the stated grain matches an independent count (for example COUNT(DISTINCT key)).
- Totals reconcile with a simple unjoined aggregate of the source table.
- Edge inputs behave correctly: NULL keys, empty periods, duplicates.
