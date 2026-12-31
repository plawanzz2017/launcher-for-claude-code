---
name: excel-formula-auditor
group: spreadsheet-financial-modeling
description: "Audit Excel formulas for wrong references, circular logic, hardcoded values, inconsistent rows and results that contradict assumptions. Use to review a model without altering it."
keywords_th: ["ตรวจสูตร Excel", "สูตรผิด", "ตรวจโมเดล Excel", "วงจรสูตร", "หาข้อผิดพลาดในสูตร", "ตรวจการอ้างอิงเซลล์", "ตรวจไฟล์ก่อนส่ง"]
keywords_en: ["formula audit", "circular reference", "trace precedents", "spreadsheet error check", "hardcoded values", "model review", "inconsistent formula"]
related: ["excel-formula-builder", "spreadsheet-validator", "reconciliation", "excel-editor"]
---
# excel-formula-auditor

## When to use
- A financial or costing workbook gives a total that looks wrong and nobody knows which formula is at fault.
- A model inherited from someone else must be reviewed before it is relied on.
- A circular reference warning or #REF! appears after sheets were edited.

## When NOT to use
- A new formula must be written: use `excel-formula-builder`.
- The data itself is dirty and needs fixing rather than the formulas: use `spreadsheet-cleaner`.

## Procedure
1. Work read-only on a copy; list sheets (including hidden), named ranges, external links (Edit Links) and calculation mode (manual vs automatic).
2. Show formulas and use Go To Special (formulas, constants, errors) to separate inputs from calculations; flag numbers typed over formulas.
3. Check row and column consistency, e.g. R1C1 notation: a formula that differs from its neighbours is a suspect.
4. Trace precedents and dependents for key outputs; find circular references and check whether iterative calculation is deliberately enabled.
5. Look for range faults: SUM ranges that stop before the last data row, whole-column mixes, wrong anchoring (`$`), lookups with approximate match where exact is needed.
6. Scan for risky constructs: hardcoded constants inside formulas, merged cells in calculation areas, volatile functions (OFFSET, INDIRECT, TODAY), mixed units or currencies, error values hidden by IFERROR.
7. Re-compute 2-3 key outputs independently and compare to the workbook.
8. Rank cells by risk (impact times likelihood).

## Output
A findings register: sheet and cell, formula text, issue, risk level, proposed correction, plus a list of cells verified OK and the independent recomputation results. No cells are changed.

## Verify
- Every flagged cell was reopened and the issue reproduced.
- Independent recomputation of key totals is within rounding of the workbook, or the gap is explained.
- The count of formula cells inspected equals the count reported by Go To Special.
