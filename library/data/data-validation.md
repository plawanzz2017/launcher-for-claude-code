---
name: data-validation
group: database-data-engineering
description: "Define and run rule-based checks on data for completeness, uniqueness, referential integrity, domain and cross-system agreement. Pick it to prove a dataset is acceptable after load or migration."
keywords_th: ["ตรวจสอบข้อมูล", "ตรวจความถูกต้องของข้อมูล", "เทียบจำนวนแถว", "ตรวจคีย์ซ้ำ", "data quality check", "ตรวจหลังย้ายข้อมูล", "กฎตรวจข้อมูล"]
keywords_en: ["data quality rules", "referential integrity", "row count reconciliation", "duplicate keys", "constraint check", "Great Expectations", "schema drift", "null rate"]
related: ["data-profiling", "data-cleansing", "reconciliation", "spreadsheet-validator"]
---
# data-validation

## When to use
- Confirming a migrated or loaded table matches its source before sign-off.
- Adding automated quality gates (not-null, unique, range, FK) to a pipeline.
- Investigating why a report total disagrees with the source system.

## When NOT to use
- Discovering what the data looks like before rules exist: use `data-profiling`.
- Fixing the bad values that checks find: use `data-cleansing`.

## Procedure
1. Collect the spec: target DDL, business rules, source of truth and acceptable tolerance per metric.
2. Check structure: column names, data types, precision and scale, nullability, and character length against the spec.
3. Check completeness: `COUNT(*)` per table and partition, and null rate per mandatory column.
4. Check uniqueness: `GROUP BY key HAVING COUNT(*) > 1` for primary and business keys.
5. Check referential integrity: `LEFT JOIN parent ... WHERE parent.key IS NULL` for every foreign key.
6. Check domain and format: allowed code values, date ranges (no 1900-01-01 placeholders), email and phone patterns, and negative quantities.
7. Check cross-system agreement: SUM, MIN, MAX and a hash such as `CHECKSUM_AGG` or `md5(string_agg(...))` per key range, plus a random sample compared field by field.
8. Classify each failure as error or warning, log it with example keys, and write the pass rate.

## Output
A rules catalogue, executable check queries, and a result report with rule, scope, failed count, pass rate and sample failing keys.

## Verify
- Each rule is shown to fail on a deliberately bad row, so the check can actually detect errors.
- Counts and checksums agree with the source, or every difference is explained.
- Rerunning the checks on the same data gives identical results.
