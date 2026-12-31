---
name: power-query-builder
group: spreadsheet-financial-modeling
description: "Build Power Query (M) transformations to import, clean, merge, append and unpivot data in Excel or Power BI with row-count reconciliation. Use for repeatable data prep that refreshes."
keywords_th: ["Power Query", "รวมไฟล์ Excel หลายไฟล์", "แปลงข้อมูลอัตโนมัติ", "Unpivot ข้อมูล", "Merge ตาราง", "เขียนสูตร M", "นำเข้าข้อมูลจากโฟลเดอร์", "รีเฟรชข้อมูล"]
keywords_en: ["power query", "M language", "merge append queries", "unpivot columns", "combine files from folder", "query folding", "data transformation"]
related: ["data-cleansing", "etl-pipeline", "spreadsheet-cleaner", "excel-to-database"]
---
# power-query-builder

## When to use
- Twelve monthly files with the same layout must be combined into one table that refreshes automatically.
- A wide report (months as columns) must be unpivoted into a tidy table before analysis.
- Two tables must be joined on a key, with unmatched rows reported.

## When NOT to use
- A one-time manual cleanup of a small sheet: use `spreadsheet-cleaner`.
- Loading into a production pipeline with scheduling and logging: use `etl-pipeline`.

## Procedure
1. Identify sources (workbook, CSV, folder, database), their refresh path, and credentials handling; never embed passwords in queries or parameters.
2. Record source row counts and key column totals as the baseline.
3. Build steps in order: Source, Promote Headers, Changed Type with an explicit culture (Thai dates and Buddhist-year values need conversion, e.g. year minus 543 when above 2500), Trim and Clean text, remove blank rows, filter.
4. Reshape: Unpivot Other Columns for wide data, Group By for aggregates, Merge Queries choosing the join kind deliberately (Left Outer, Inner, Anti for orphan detection), Append for stacked files.
5. Use parameters for folder paths and dates; give every step a meaningful name; keep a staging query as connection-only and load only final tables.
6. Check for query folding on database sources (View Native Query) and keep foldable steps before non-foldable ones.
7. Inspect error rows with Keep Errors and decide handling instead of silently removing them.
8. Reconcile output rows and totals against the baseline.

## Output
Power Query M code (Advanced Editor text) per query, a description of each query's load destination, and a reconciliation table of rows and totals in versus out.

## Verify
- Output row count equals input rows minus documented filters, and key totals match.
- A Left Outer merge does not multiply rows (duplicate keys on the right side checked).
- Refresh after adding a new source file succeeds with no errors.
