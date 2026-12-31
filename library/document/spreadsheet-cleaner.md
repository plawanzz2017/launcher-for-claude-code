---
name: spreadsheet-cleaner
group: spreadsheet-financial-modeling
description: "Clean messy spreadsheet data: trim spaces, fix text-numbers and dates, de-duplicate, standardize headers and IDs, with a change log and reconciliation. Use when data is unreliable before analysis."
keywords_th: ["ทำความสะอาดข้อมูล Excel", "ล้างข้อมูลซ้ำ", "แก้ข้อมูลสกปรก", "ลบช่องว่างเกิน", "แก้วันที่ผิดรูปแบบ", "ตัวเลขเป็นข้อความ", "จัดรูปแบบข้อมูลให้เหมือนกัน", "ตรวจข้อมูลซ้ำ"]
keywords_en: ["data cleaning", "remove duplicates", "trim whitespace", "text to number", "standardize dates", "normalize headers", "fix leading zeros"]
related: ["data-cleansing", "data-profiling", "data-validation", "excel-editor"]
---
# spreadsheet-cleaner

## When to use
- An exported customer or ledger list has extra spaces, mixed case, duplicate rows and inconsistent date formats.
- Numbers are stored as text, so sums and pivots are wrong.
- Several departments' sheets must be standardized before merging.

## When NOT to use
- The cleanup must run on a schedule from changing source files: use `power-query-builder`.
- The aim is only to measure data quality without changing it: use `data-profiling`.

## Procedure
1. Keep the raw sheet untouched; clean in a copy and record starting row count, column count and key totals.
2. Profile each column: blanks, distinct counts, data-type mix, min/max, and suspicious values.
3. Normalize headers (single header row, no merged cells, unique names, no trailing spaces) and unmerge cells by filling values down.
4. Clean text: TRIM, CLEAN and replace non-breaking spaces (CHAR(160)); standardize case and spelling variants via a mapping table, not ad-hoc edits.
5. Fix types: convert text-numbers (strip thousand separators and currency symbols), parse dates explicitly and convert Buddhist years (above 2500, subtract 543); keep IDs, phone numbers and 13-digit tax IDs as text so leading zeros survive.
6. De-duplicate on a defined key (not whole-row only); review duplicates with differing values instead of auto-deleting them in the data, and move removed rows to a rejects sheet.
7. Flag, do not guess, missing or impossible values.
8. Write a change log with counts per rule.

## Output
A cleaned sheet, the untouched raw sheet, a rejects sheet, and a change log (rule, rows affected) with a before/after reconciliation.

## Verify
- Rows after cleaning plus rows in rejects equal the starting row count.
- Numeric column totals before and after agree, except for documented text-number conversions.
- No leading or trailing spaces, no text-typed dates and no duplicate keys remain (spot check with COUNTIF).
