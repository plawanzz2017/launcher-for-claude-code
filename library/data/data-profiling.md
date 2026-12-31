---
name: data-profiling
group: database-data-engineering
description: "Profile tables and files to measure row counts, null rates, distinct values, patterns, ranges and key candidates. Pick it first when data is unfamiliar, before mapping, cleansing or migration."
keywords_th: ["วิเคราะห์โครงสร้างข้อมูล", "สำรวจข้อมูล", "ตรวจคุณภาพข้อมูลเบื้องต้น", "หาคีย์หลัก", "ค่าว่างกี่เปอร์เซ็นต์", "data profile", "ดูการกระจายข้อมูล"]
keywords_en: ["column statistics", "null percentage", "cardinality", "pattern analysis", "key candidate discovery", "frequency distribution", "functional dependency", "min max"]
related: ["data-validation", "data-cleansing", "anomaly-detection", "data-lineage"]
---
# data-profiling

## When to use
- Receiving an unfamiliar database or CSV and needing to know what is really in it.
- Finding primary-key candidates and orphan relationships before writing a migration mapping.
- Quantifying quality issues (nulls, placeholders, mixed formats) to scope a cleansing effort.

## When NOT to use
- Enforcing pass/fail rules on data: use `data-validation`.
- Correcting the problems found: use `data-cleansing`.

## Procedure
1. Read the catalog first: `INFORMATION_SCHEMA.COLUMNS`, declared keys, indexes and row estimates. Profile on a read-only connection, sampling large tables (state the sample method and size).
2. Per table: exact row count and, for time-based data, the min and max of the load or event date.
3. Per column: null count and percent, empty-string count, distinct count, cardinality ratio (`distinct/non-null`), min, max, mean, median, standard deviation, and min and max length.
4. Top-N frequency list for low-cardinality columns, to reveal code values and placeholders ('N/A', 0, 9999-12-31).
5. Pattern profile: map characters to A/9/x masks to expose mixed date, phone and ID formats. Check for non-UTF-8 and Thai encoding mojibake.
6. Key discovery: test single and composite columns where `COUNT(*) = COUNT(DISTINCT ...)` and no nulls. Test candidate foreign keys by anti-join to count orphans.
7. Detect numeric outliers (IQR) and suspicious dependencies such as one code mapping to several descriptions.
8. Rank issues by impact and propose rules for the next step.

## Output
A profile report per table and column with the statistics above, key and relationship candidates, and a prioritized issue list with example values.

## Verify
- Row counts match an independent `COUNT(*)`, and null plus non-null equals total for each column.
- Each claimed key candidate has zero duplicates when re-queried on the full table.
- Sampled stats are labelled as sampled, and reruns on the same sample agree.
