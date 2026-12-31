---
name: data-lakehouse
group: database-data-engineering
description: "Build lakehouse tables on object storage with an open table format (Delta, Iceberg or Hudi): medallion layers, partitioning, MERGE upserts, compaction and retention."
keywords_th: ["เลคเฮาส์", "data lake", "ตาราง Delta", "ชั้น bronze silver gold", "จัดเก็บไฟล์ parquet", "time travel ข้อมูล"]
keywords_en: ["Delta Lake", "Apache Iceberg", "medallion architecture", "parquet partitioning", "MERGE INTO", "small files compaction", "time travel"]
related: ["data-warehouse", "elt-pipeline", "change-data-capture", "data-lineage"]
---
# data-lakehouse

## When to use
- Designing bronze/silver/gold layers over raw files landed from source systems.
- Replacing append-only parquet folders with a table format that supports upserts and schema evolution.
- Fixing slow reads caused by thousands of small files or bad partitioning.

## When NOT to use
- A classic star schema on a relational engine: use `data-warehouse`.
- Streaming row-level changes from a source database log: use `change-data-capture`.

## Procedure
1. Confirm the table format, engine (Spark, Trino, etc.) and storage layer; do not assume one.
2. Bronze: land raw data unchanged with ingest timestamp, source file name and batch id.
3. Silver: cast types, deduplicate by business key (latest by change timestamp), apply MERGE INTO for upserts.
4. Gold: build aggregates or dimensional models for consumers.
5. Choose partition columns with low cardinality, usually a date; avoid partitioning by a key that yields tiny files.
6. Schedule compaction (e.g. OPTIMIZE or the format's rewrite-files procedure) and set snapshot retention (VACUUM or expire_snapshots) longer than the longest running reader and the recovery window.
7. Define schema-evolution policy: allow added columns, reject type changes without review.
8. Record lineage and the batch id on every layer so a bad batch can be rolled back via time travel.

## Output
- Table DDL per layer with partition and retention settings.
- Merge/transform SQL or job code.
- Maintenance schedule and rollback runbook.

## Verify
- Row counts reconcile bronze to silver after dedup, with the rejected rows counted.
- Re-running the same batch leaves the silver table unchanged (idempotent).
- Average file size after compaction is in the intended range, and a time-travel read of the previous version works.
