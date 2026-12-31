---
name: spreadsheet-validator
group: spreadsheet-financial-modeling
description: "Audits a workbook for broken formulas, hardcodes, inconsistent ranges, and totals that do not reconcile. Use before sharing or relying on any spreadsheet model."
keywords_th: ["ตรวจสอบสเปรดชีต", "ตรวจสูตร Excel", "สูตรผิด", "หาข้อผิดพลาดในไฟล์ Excel", "ตรวจยอดรวมไม่ตรง", "ตรวจโมเดลก่อนส่ง"]
keywords_en: ["workbook audit", "formula error check", "#REF! #DIV/0!", "hardcoded values", "circular reference", "cross-foot check", "model integrity"]
related: ["excel-formula-auditor", "data-validation", "reconciliation", "spreadsheet-cleaner"]
---
# spreadsheet-validator

## When to use
- A finance team hands over a workbook and asks whether the numbers can be trusted before a board or lender submission.
- A total on a summary sheet does not match the sum of its source sheet and nobody knows why.
- A model was edited by several people and you suspect overwritten formulas or broken links.

## When NOT to use
- Rewriting or building formulas from scratch: use `excel-formula-builder`.
- Cleaning messy imported data tables: use `spreadsheet-cleaner`.

## Procedure
1. Inventory the workbook: sheet names, hidden sheets, hidden rows/columns, defined names, external links, and calculation mode (manual vs automatic).
2. Scan every cell for error values (#REF!, #DIV/0!, #N/A, #VALUE!, #NAME?) and list the address of each.
3. Compare formulas across each row or column in R1C1 form to find cells whose formula differs from neighbours, including constants typed over formulas.
4. Check SUM and range references for omitted rows, ranges that stop short of the last data row, and double-counted subtotals.
5. Trace precedents of key outputs and look for circular references that are not intentional iterative calculations.
6. Cross-foot: row totals must equal column totals, and each period total must equal the sum of its components.
7. Check units, signs, and periods (thousands vs units, monthly vs annual, currency).
8. Classify findings as critical, major, or minor, with a proposed fix each; do not alter the source file unless asked.

## Output
A validation report table with columns: sheet, cell address, issue type, severity, evidence (formula text and value), proposed fix. Add a summary of counts per severity and an overall pass/fail verdict.

## Verify
- Re-run the scan after any fix and confirm the error count for each fixed address is zero.
- Confirm key output cells still match the original values unless a finding explicitly changes them.
- Spot-check at least three flagged items by hand in the file to confirm they are true positives.
