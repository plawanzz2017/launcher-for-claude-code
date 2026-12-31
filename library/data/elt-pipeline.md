---
name: elt-pipeline
group: database-data-engineering
description: "Build extract-load-transform flows that land raw data in the warehouse first, then transform with set-based SQL layers. Pick it for cloud or lakehouse targets with cheap compute."
keywords_th: ["สร้าง ELT", "โหลดก่อนแปลง", "แปลงข้อมูลในคลัง", "ชั้นข้อมูลดิบ", "dbt", "pipeline คลังข้อมูล", "แปลงด้วย SQL"]
keywords_en: ["raw layer", "medallion architecture", "dbt models", "bronze silver gold", "in-warehouse transform", "incremental model", "Snowflake BigQuery"]
related: ["etl-pipeline", "data-warehouse", "data-lakehouse", "data-lineage"]
---
# elt-pipeline

## When to use
- Landing raw source tables unchanged in a warehouse, then building cleaned and modelled layers in SQL.
- Converting a legacy ETL job into raw, staging and mart layers with incremental models.
- Setting up bronze, silver and gold layers on a lakehouse.

## When NOT to use
- Transforming in flight before the target accepts data: use `etl-pipeline`.
- Designing the warehouse dimensional model itself: use `data-warehouse`.

## Procedure
1. Confirm the target engine, source list, load frequency and retention of raw data.
2. Land raw data append-only with `_loaded_at`, `_batch_id` and `_source`. Keep source column names and types as strings if typing is uncertain.
3. Build a staging layer: rename, cast with safe functions (`TRY_CAST`, `SAFE_CAST`), deduplicate with `ROW_NUMBER() OVER (PARTITION BY key ORDER BY _loaded_at DESC) = 1`.
4. Build mart models as incremental: filter on a watermark and merge on the unique key. Document the full-refresh path.
5. Add tests per model: `unique`, `not_null`, `relationships`, and accepted values. Fail the run on error-severity tests.
6. Record lineage between layers and the owner of each model.
7. Track cost: bytes scanned or warehouse credits per run, and partition or cluster on the filter column.
8. Reconcile row counts from raw to staging to mart, and explain every delta.

## Output
Layered SQL or model files, test definitions, a run schedule and a layer-to-layer reconciliation table.

## Verify
- Staging row count equals raw count minus documented duplicates.
- Unique and not-null tests pass on every mart key.
- A full refresh and an incremental run produce the same results for the same window.
