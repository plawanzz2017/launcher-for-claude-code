---
name: schema-conversion
group: database-data-engineering
description: "Convert a database schema between engines (e.g. SQL Server or Oracle to PostgreSQL): type mapping, keys, defaults, identity and constraints, with DDL and a loss report."
keywords_th: ["แปลง schema", "ย้ายโครงสร้างตาราง", "แปลงชนิดข้อมูล", "แปลง DDL", "ย้ายฐานข้อมูลข้ามค่าย", "เทียบชนิดข้อมูล"]
keywords_en: ["DDL translation", "type mapping", "cross-engine migration", "identity to sequence", "collation mapping", "constraint conversion"]
related: ["database-migration", "data-mapping", "database-design"]
---
# schema-conversion

## When to use
- Translating SQL Server DDL to PostgreSQL, or DB2/Oracle/MySQL DDL to another engine.
- Building a source-to-target type mapping table before an ETL load.
- Reviewing generated DDL from a conversion tool for silent precision or semantics loss.

## When NOT to use
- Moving the data and cut-over planning itself: use `database-migration`.
- Tuning queries on the finished schema: use `sql-optimizer`.

## Procedure
1. Confirm source and target engine and version, plus the target collation and encoding.
2. Extract the source catalog (INFORMATION_SCHEMA, sys.* views, SYSCAT.*, or db2look) rather than reading hand-written scripts.
3. Write a mapping table per column: e.g. NVARCHAR(n) to varchar(n), DATETIME2 to timestamp, BIT to boolean, UNIQUEIDENTIFIER to uuid, MONEY to numeric(19,4). Flag every lossy mapping.
4. Convert identity/auto-increment to GENERATED ... AS IDENTITY or sequences, and reset sequence values to max(key)+1.
5. Check identifier rules: case folding, reserved words, length limits, and quoting.
6. Recreate PK, UNIQUE, FK, CHECK and defaults; check NULL vs empty-string semantics (Oracle treats them alike) and case-sensitive comparisons.
7. Apply the DDL to a scratch database only, then diff the resulting catalog against the mapping table.

## Output
- Target DDL script, ordered by dependency.
- Mapping table (column, source type, target type, risk).
- List of unconverted objects (triggers, procedures, computed columns) with the reason.

## Verify
- Column count and nullability in the target catalog match the mapping table for every table.
- Sample rows round-trip with no truncation, rounding or encoding change on decimal, date and Thai text columns.
- Every source constraint exists in the target, or is listed as intentionally dropped.
