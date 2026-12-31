---
name: excel-to-database
group: spreadsheet-financial-modeling
description: "Load Excel workbooks into a relational database via typed staging tables with reconciliation. Use when migrating spreadsheet data into SQL tables."
keywords_th: ["นำเข้า excel เข้าฐานข้อมูล", "โหลดไฟล์ excel ลง sql", "แปลงสเปรดชีตเป็นตาราง", "import excel", "ย้ายข้อมูลจาก excel", "กระทบยอดหลังนำเข้า"]
keywords_en: ["import xlsx to SQL", "staging table load", "bulk insert spreadsheet", "workbook migration", "row count reconciliation", "data type mapping"]
related: ["data-mapping", "etl-pipeline", "data-validation", "spreadsheet-cleaner"]
---
# excel-to-database

## When to use
- A finance team keeps monthly data in a multi-sheet workbook and wants it in PostgreSQL or SQL Server tables.
- A one-off or recurring load of an .xlsx or .csv export into a staging schema is needed.
- Spreadsheet columns need typing, keys and constraints before reporting queries can run.

## When NOT to use
- The task is only fixing formulas or layout inside the workbook: use `excel-formula-auditor` or `spreadsheet-cleaner`.
- The source is a live ERP or SAP system, not a file: use `etl-pipeline`.

## Procedure
1. Profile every sheet: header row position, merged cells, hidden rows or sheets, subtotal rows, blank-padded ranges. Do not load raw data into the chat; read it with a script.
2. Write a column map: source header, target name, SQL type, nullability, key role. Confirm unknowns with the user.
3. Normalize risky values: ID columns with leading zeros stay text, Excel serial dates converted (check the 1900 vs 1904 date system), Thai Buddhist years (พ.ศ.) minus 543, decimal separators, trailing spaces.
4. Create a staging table with all columns as text plus source_file, sheet, row_number. Load by bulk method (COPY, BULK INSERT or batched inserts) into DEV or a scratch schema only; never write to production unless explicitly instructed.
5. Cast into typed target tables; route failures to a rejects table with the reason instead of dropping rows.
6. Add primary key and unique constraints; check duplicates before adding them.
7. Make the load idempotent (truncate-and-reload staging or upsert on key).
8. Reconcile and write the report.

## Output
A load script, the column map, and a reconciliation report: source rows vs loaded vs rejected, with control totals.

## Verify
- Source data-row count equals loaded plus rejected rows per sheet.
- SUM of each numeric column and MIN/MAX of each date column match the source within rounding.
- Key uniqueness holds and a second run produces no duplicates.
