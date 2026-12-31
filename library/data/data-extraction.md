---
name: data-extraction
group: database-data-engineering
description: "Pull data out of databases, files or APIs with defined filters, batching and watermarks, plus row-count evidence. Pick it when you need a faithful, repeatable extract before any transform."
keywords_th: ["ดึงข้อมูล", "ส่งออกข้อมูล", "export ข้อมูล", "ดึงข้อมูลจากฐานข้อมูล", "extract data", "ดึงข้อมูลเป็นชุด", "ดึงข้อมูลส่วนต่าง"]
keywords_en: ["data export", "incremental extract", "watermark", "bulk export", "bcp", "COPY TO", "pagination", "full load"]
related: ["etl-pipeline", "sap-data-extraction", "sql-query-builder", "change-data-capture"]
---
# data-extraction

## When to use
- Exporting a large table to CSV or Parquet in batches without locking the source.
- Building an incremental extract keyed on a modified-date or ID watermark.
- Pulling records from a REST API with pagination and rate limits into staging.

## When NOT to use
- Transforming and loading into a target model end to end: use `etl-pipeline`.
- Capturing row-level changes from transaction logs: use `change-data-capture`.

## Procedure
1. Confirm source, access mode (read-only account), volume estimate and the extract window. Run a `COUNT(*)` for the same filter first.
2. Pick the method: `bcp`/`sqlcmd`, `COPY ... TO`, `SELECT ... INTO OUTFILE`, or a driver cursor with a fetch size. Avoid `SELECT *`; list columns explicitly.
3. Choose full or incremental. For incremental, store the high watermark in a control table and extract `> last_watermark AND <= snapshot_upper` so that no row is missed or duplicated.
4. Set encoding (UTF-8), delimiter, quote and escape rules, NULL representation, and ISO 8601 timestamps with explicit time zone.
5. Batch by key range or date slice, with retry and a per-batch manifest of file name, row count and hash.
6. For APIs, handle pagination cursors, HTTP 429 backoff and idempotent re-runs.
7. Reconcile extracted rows against the source count and compare aggregates of numeric columns.
8. Mask or exclude sensitive columns unless the user has authorized them.

## Output
Extract files plus a manifest (batch, key range, rows, hash, watermark) and the extraction script or SQL.

## Verify
- Sum of batch row counts equals the source `COUNT(*)` for the same filter.
- Re-running the same window produces identical hashes with no duplicate keys.
- Special characters, NULLs and date boundaries round-trip unchanged on a sampled spot check.
