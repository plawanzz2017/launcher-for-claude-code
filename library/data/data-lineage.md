---
name: data-lineage
group: database-data-engineering
description: "Builds source-to-target column lineage and impact analysis from SQL, views, stored procedures and ETL jobs. Pick it to trace where a field comes from or what breaks if it changes."
keywords_th: ["สายข้อมูล", "ที่มาของข้อมูล", "ติดตามคอลัมน์", "วิเคราะห์ผลกระทบ", "ความสัมพันธ์ตาราง", "แผนผังการไหลของข้อมูล", "source to target", "dependency ของ view"]
keywords_en: ["column-level lineage", "impact analysis", "upstream downstream", "dependency graph", "source to target mapping", "view dependencies", "data flow diagram", "provenance"]
related: ["data-mapping", "etl-pipeline", "data-governance", "change-data-capture"]
---
# data-lineage

## When to use
- A report column shows a wrong value and its origin across staging, warehouse and mart tables must be found.
- A column rename or type change is planned and every dependent view, procedure and job must be listed first.
- An audit asks for documented flow of a regulated field from source system to dashboard.

## When NOT to use
- Defining ownership, classification or retention policy: use `data-governance`.
- Writing the field-level transformation rules for a new load: use `data-mapping`.

## Procedure
1. Confirm the DBMS and the scope: which schemas, ETL tool folders and scheduler jobs are in play.
2. Extract declared dependencies from the catalog (for SQL Server `sys.sql_expression_dependencies`, for PostgreSQL view definitions and `pg_depend`). Dynamic SQL and external scripts are not captured by these; list them as gaps.
3. Parse the SQL of views, procedures and ETL steps. Record each edge as (source object, source column, target object, target column, transformation expression, job name).
4. Mark edges that are constants, lookups or aggregations, since they break a one-to-one column trace.
5. Load edges into an edge table and detect cycles before traversal.
6. Run impact analysis with a recursive CTE, upstream and downstream, with a depth limit.
7. Render the graph as a diagram file under the project docs folder and cross-check three columns by hand against code.

## Output
An edge table (CSV or SQL), a diagram file, an impact list for the requested column, and a list of untraceable links with the reason.

## Verify
- Every target column has at least one source edge or is explicitly marked constant or generated.
- The recursive traversal terminates and reports no cycle, or reports the cycle explicitly.
- A sampled value traced by key through each hop matches the lineage claimed.
