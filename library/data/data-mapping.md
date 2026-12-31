---
name: data-mapping
group: database-data-engineering
description: "Produce source-to-target field mapping specs with type conversions, code-table lookups, default and NULL rules, and lineage. Pick it before writing migration or ETL logic."
keywords_th: ["แมปฟิลด์", "จับคู่คอลัมน์", "ตารางแมปข้อมูล", "source to target", "แปลงชนิดข้อมูล", "map code", "สเปกการย้ายข้อมูล"]
keywords_en: ["source-to-target mapping", "STTM", "field mapping spreadsheet", "type conversion", "lookup table", "crosswalk", "transformation rules", "default values"]
related: ["schema-conversion", "etl-pipeline", "database-migration"]
---
# data-mapping

## When to use
- Migrating from a legacy or ERP schema to a new database and needing a field-level specification.
- Translating status and unit codes between two systems with a crosswalk table.
- Handing ETL developers an unambiguous spec for each target column.

## When NOT to use
- Converting DDL and dialect syntax between database engines: use `schema-conversion`.
- Building and running the load jobs: use `etl-pipeline`.

## Procedure
1. Obtain both schemas (DDL or catalog export) and a data sample from each side. Confirm which system is the source of truth for each entity.
2. List every target column. Assign exactly one source: column, expression, constant or generated key. Mark unmapped targets and unused source columns explicitly.
3. Record for each row: source table and column, source type, target type, length and precision, nullability, and the transformation rule in executable form.
4. Define type conversions with explicit formats: date masks, decimal scale and rounding, Buddhist-year to Gregorian conversion where relevant, encoding, and boolean encodings.
5. Build crosswalk tables for coded values with an explicit default or reject action for unmapped codes.
6. Specify keys: business key, surrogate key generation, and how parent keys are resolved for foreign keys. State the load order of tables.
7. Define NULL, default and truncation behavior per column, and which violations reject a row.
8. Walk five sample source rows through the mapping by hand and compare with the expected target rows.

## Output
A mapping workbook or table (source, target, rule, type, null rule, example), crosswalk tables, load order and open questions list.

## Verify
- Every target column has exactly one mapping or a documented reason for none.
- No mapped value exceeds the target length, precision or domain, as tested on real sample data.
- The hand-traced sample rows match what the generated transform produces.
