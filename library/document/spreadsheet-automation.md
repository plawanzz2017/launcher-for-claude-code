---
name: spreadsheet-automation
group: spreadsheet-financial-modeling
description: "Automate repetitive spreadsheet work with Power Query, Office Scripts, VBA or Python (openpyxl/pandas) so refreshes are repeatable and logged. Use when the same steps run every period."
keywords_th: ["ทำสเปรดชีตอัตโนมัติ", "แมโคร", "เขียนสคริปต์ Excel", "รีเฟรชข้อมูลอัตโนมัติ", "ลดงานซ้ำ", "Power Query", "ทำรายงานอัตโนมัติ"]
keywords_en: ["VBA macro", "openpyxl", "pandas Excel", "Office Scripts", "scheduled refresh", "batch process workbooks"]
related: ["workflow-automation", "power-query-builder", "excel-formula-builder", "rpa-automation"]
---
# spreadsheet-automation

## When to use
- A monthly report is built by copy, paste and manual formulas, and the steps are always the same.
- Dozens of workbooks must be consolidated or have the same change applied.
- Source files arrive in a folder and need cleaning and loading into a standard template.

## When NOT to use
- A single formula is needed: use `excel-formula-builder`.
- The task is a multi-system business process rather than spreadsheet steps: use `workflow-automation`.

## Procedure
1. Confirm with the user: Excel version, whether macros are allowed by policy, input location, output location, run frequency and who runs it.
2. Write the manual steps down and choose the lightest tool: Power Query for imports and reshaping, formulas for calculation, Python with openpyxl or pandas for batch work, and VBA or Office Scripts only if the logic must live in the workbook.
3. Put paths, period, thresholds and sheet names in a Parameters sheet or a config file. Never hard-code them, and never put credentials in scripts.
4. Make the run repeatable: it must clear or overwrite its outputs, and a second run on the same input must give the same result.
5. Add validation inside the script: row counts, required columns, duplicate keys, and control totals before and after the transform. Stop with a clear message when a check fails.
6. Write a run log with timestamp, input file names, row counts and result. Test on a copy and keep the original untouched.
7. Recalculate formulas after a Python write, because openpyxl does not compute values.

## Output
The script or query, a Parameters sheet or config, a short run instruction, a sample log and the list of validation checks.

## Verify
- Two consecutive runs on the same input give identical outputs.
- Output totals equal input totals after the transform.
- A deliberately broken input file stops the run with a readable error.
