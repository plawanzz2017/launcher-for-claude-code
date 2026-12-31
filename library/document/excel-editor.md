---
name: excel-editor
group: spreadsheet-financial-modeling
description: "Modify an existing Excel workbook safely: insert rows, fix formulas, update data or restructure sheets while preserving formats and links. Use when changing a file that already exists."
keywords_th: ["แก้ไฟล์ Excel", "แก้ไข Excel", "เพิ่มคอลัมน์", "อัปเดตข้อมูล Excel", "แก้สูตรเดิม", "ปรับโครงสร้างชีต", "แก้ไฟล์เดิม"]
keywords_en: ["edit workbook", "modify spreadsheet", "update existing xlsx", "insert rows columns", "restructure sheets", "change formulas", "preserve formatting"]
related: ["excel-creator", "excel-formula-auditor", "spreadsheet-cleaner", "spreadsheet-validator"]
---
# excel-editor

## When to use
- A monthly workbook needs new rows, columns or a new period added without breaking totals.
- Formulas across a sheet must be updated after a business rule or rate changes.
- Sheets in an existing model must be reorganized or merged while keeping references intact.

## When NOT to use
- The workbook does not exist yet: use `excel-creator`.
- The task is only to review formulas for errors without changing them: use `excel-formula-auditor`.

## Procedure
1. Work on a copy; record file name, size and modified date, and never overwrite the original.
2. Inventory the workbook: sheets (including hidden), named ranges, tables, external links, data validation, conditional formats, macros (.xlsm must stay .xlsm), protected ranges.
3. Capture a baseline: key totals, row counts and a few sample cell values per sheet.
4. State the change list in plain terms (cell/range, before, after) before applying it.
5. Apply changes with attention to range expansion: inserted rows inside SUM ranges, tables auto-extending, absolute vs relative anchors, and references from other sheets.
6. Preserve formatting, column widths, number formats and print areas; do not convert formulas to values unless asked.
7. Recalculate, then compare against the baseline; every difference must be explained by the change list.
8. Log changes on a change-log sheet or in the report.

## Output
The edited workbook saved as a new file, plus a change log (location, before, after, reason) and a baseline-vs-after totals comparison.

## Verify
- Unchanged areas have identical totals and sample values versus the baseline.
- No new #REF!, #NAME? or broken external links appear.
- Macros, hidden sheets, named ranges and validation rules still exist after saving.
