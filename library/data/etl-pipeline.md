---
name: etl-pipeline
group: database-data-engineering
description: "Design and build extract-transform-load jobs with staging, idempotent loads, error handling and reconciliation. Pick it when data must be reshaped before it lands in the target."
keywords_th: ["สร้าง ETL", "ท่อข้อมูล", "โหลดข้อมูลเข้าคลัง", "แปลงข้อมูลแล้วโหลด", "etl job", "ย้ายข้อมูลเป็นชุด", "ตารางพักข้อมูล"]
keywords_en: ["staging table", "upsert", "MERGE", "idempotent load", "data pipeline", "batch load", "SSIS", "dead letter"]
related: ["elt-pipeline", "data-mapping", "data-validation", "data-extraction"]
---
# etl-pipeline

## When to use
- Moving source data into a reporting database after cleansing and type conversion in the pipeline.
- Building a nightly batch that upserts dimension and fact tables from staging.
- Replacing a fragile script with a restartable job that logs rejects.

## When NOT to use
- Loading raw data first and transforming inside the warehouse: use `elt-pipeline`.
- Only defining column-to-column rules: use `data-mapping`.

## Procedure
1. Inventory sources, target schema, volumes, latency need and the business key of each entity.
2. Create staging tables that mirror the source with load metadata: batch_id, loaded_at, source_file, row_hash.
3. Write transforms explicitly: type casts, trimming, code-table lookups, surrogate key assignment, SCD type 1 or 2 handling.
4. Load idempotently: `MERGE` or `INSERT ... ON CONFLICT DO UPDATE` on the business key, inside a transaction per batch, so a rerun does not duplicate rows.
5. Route failing rows to a reject table with the reason code. Never silently drop them.
6. Add a control table with start, end, status, rows read, rows written and rows rejected. Retry only from the failed batch.
7. Reconcile: read = written + rejected, and compare SUM/COUNT between source and target per partition.
8. Schedule it and send failures to the status notification channel.

## Output
Pipeline code or SQL scripts, DDL for staging, control and reject tables, a run log and a reconciliation report.

## Verify
- rows_read equals rows_written plus rows_rejected for every batch.
- Running the same batch twice leaves target counts and checksums unchanged.
- No duplicate business keys and no orphan foreign keys in the target after load.
