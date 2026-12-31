---
name: data-governance
group: database-data-engineering
description: "Sets up data ownership, column classification, quality rules, access roles and retention for a database or warehouse. Pick it when data needs a catalog and enforceable policy."
keywords_th: ["ธรรมาภิบาลข้อมูล", "จัดชั้นความลับข้อมูล", "ผู้รับผิดชอบข้อมูล", "นโยบายข้อมูล", "คุณภาพข้อมูล", "data catalog", "PDPA ข้อมูลส่วนบุคคล", "ระยะเวลาเก็บข้อมูล"]
keywords_en: ["data steward", "data owner", "data catalog", "column classification", "retention policy", "data quality rules", "business glossary", "access policy"]
related: ["data-lineage", "data-privacy-review", "data-validation", "data-profiling"]
---
# data-governance

## When to use
- A warehouse or OLTP database has no recorded owner or steward per table, and a catalog must be created.
- Columns must be tagged public, internal, confidential or personal data before sharing or migration.
- Quality thresholds, role-based access and retention periods need to be written down and made checkable.

## When NOT to use
- Tracing which source column feeds which target column: use `data-lineage`.
- Profiling or cleaning actual values in a dataset: use `data-profiling` or `data-cleansing`.

## Procedure
1. Confirm the DBMS and the regulations that apply (for example PDPA, or internal policy). Do not assume either.
2. Inventory objects from `information_schema.tables` and `information_schema.columns` (or the system catalog of the confirmed DBMS). Save row counts per table.
3. Assign a business owner and a technical steward to every table. Mark unknown ones as an open item, never guess.
4. Classify each column against a fixed scale. Flag direct identifiers (national ID, phone, email) and quasi-identifiers.
5. Define quality rules per critical column: completeness (non-NULL %), uniqueness (key duplicates), validity (type, range, domain), timeliness (max load lag). Give each a numeric threshold.
6. Map roles to least-privilege GRANT statements. Write them as a script for review, not executed against production.
7. Set retention per table (period, trigger date column, disposal method) and record which job enforces it.
8. Build a glossary linking business terms to physical columns.

## Output
A catalog table (object, column, owner, steward, classification, rule, threshold, retention) plus a reviewable GRANT script and a list of open items.

## Verify
- Catalog column count equals the `information_schema.columns` count; no unclassified column remains.
- Every quality rule has a threshold and a query that returns the measured value.
- No role has a broader grant than its documented purpose requires.
