---
name: excel-creator
group: spreadsheet-financial-modeling
description: "Build a new Excel workbook from data and assumptions, with separated inputs, formulas, outputs and reconciliation checks. Use when starting a model or report from scratch."
keywords_th: ["สร้างไฟล์ Excel", "ทำตาราง Excel", "สร้างโมเดลการเงิน", "ทำรายงาน Excel", "สร้างแบบฟอร์ม Excel", "ทำสูตรคำนวณ", "ทำงบประมาณ Excel"]
keywords_en: ["build workbook", "new spreadsheet", "financial model template", "xlsx generation", "assumptions sheet", "structured tables", "model layout"]
related: ["excel-editor", "excel-formula-builder", "financial-model-builder", "spreadsheet-reporting"]
---
# excel-creator

## When to use
- The user needs a new budget, forecast or cost-calculation workbook that does not exist yet.
- Raw data must be turned into a structured report workbook with totals and summary sheets.
- A repeatable template is needed so others can enter inputs and get calculated outputs.

## When NOT to use
- An existing workbook must be changed in place: use `excel-editor`.
- Only one formula or lookup is needed: use `excel-formula-builder`.

## Procedure
1. Confirm purpose, periods (monthly/quarterly, fiscal year start), currency, units and who will edit it.
2. Define variables and sources in writing; list every input with its unit and origin.
3. Lay out sheets as Inputs, Calc, Output, Checks; keep every assumption in one place and never hardcode constants inside formulas.
4. Store data as Excel Tables with structured references and named ranges for key inputs; use consistent column formulas across all rows.
5. Apply conventions: blue font for inputs, black for formulas, number formats with units, frozen headers, data validation (lists, date and number ranges) on input cells.
6. Add check cells: sum of detail = control total, balance difference = 0, row counts match source; show one overall OK/ERROR flag.
7. Recalculate and scan for #REF!, #DIV/0!, #N/A and text stored as numbers; test with a zero, a blank and a negative input.
8. Document assumptions and sheet guide on a README sheet.

## Output
An .xlsx workbook with Inputs, Calc, Output and Checks sheets, working formulas, and a short summary of assumptions and open questions.

## Verify
- All check cells show zero difference and the overall flag is OK.
- Changing one input flows through to the outputs as hand-calculated for a sample row.
- No error values and no hardcoded numbers inside formulas (Find for constants in formula view).
