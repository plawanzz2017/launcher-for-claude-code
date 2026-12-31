---
name: excel-formula-builder
group: spreadsheet-financial-modeling
description: "Write and test a specific Excel formula such as XLOOKUP, SUMIFS, INDEX/MATCH, LET or array logic, with edge-case handling. Use when the user needs a formula for a stated rule."
keywords_th: ["เขียนสูตร Excel", "สูตร VLOOKUP", "สูตร SUMIFS", "สูตรหาค่า", "สูตรนับตามเงื่อนไข", "สูตร IF ซ้อน", "สูตรรวมตามเงื่อนไข", "สูตรวันที่"]
keywords_en: ["excel formula", "XLOOKUP INDEX MATCH", "SUMIFS COUNTIFS", "LET LAMBDA", "dynamic array", "nested IF", "lookup formula"]
related: ["excel-formula-auditor", "excel-creator", "excel-editor", "power-query-builder"]
---
# excel-formula-builder

## When to use
- The user describes a rule in words ("sum sales for this region and month, else 0") and needs the formula.
- A VLOOKUP breaks when columns are inserted and should become XLOOKUP or INDEX/MATCH.
- A long nested IF must be simplified using IFS, SWITCH, LET or a lookup table.

## When NOT to use
- An entire workbook of formulas must be checked for errors: use `excel-formula-auditor`.
- Data needs reshaping or merging before any formula is applicable: use `power-query-builder`.

## Procedure
1. Restate the rule with a worked example row: inputs, expected result, and which columns and sheets are involved.
2. Confirm the Excel version and locale; XLOOKUP, LET and dynamic arrays need Excel 2021/365, and some locales use `;` instead of `,` as the argument separator.
3. Choose the function: SUMIFS/COUNTIFS for conditional aggregation, XLOOKUP or INDEX/MATCH with exact match (match type 0) for lookups, SUMPRODUCT for weighted sums.
4. Decide anchoring: `$` for lookup ranges and constants, relative refs for the row being filled; prefer table structured references or named ranges over fixed ranges.
5. Handle edge cases deliberately: blanks, text-formatted numbers, trailing spaces, duplicates in the key, missing keys. Use IFERROR or the XLOOKUP not-found argument only for expected misses, not to hide faults.
6. Test on at least 3 rows including a miss, a blank and a duplicate, and compare with manual calculation.
7. Explain the formula in plain words next to it.

## Output
The formula in a code block, a one-line explanation, assumptions on version and locale, and a small test table of inputs, expected and actual results.

## Verify
- Expected and actual results match on all test rows including edge cases.
- Filling the formula down or across does not shift any range unexpectedly.
- A deliberately wrong key returns the designed fallback rather than a wrong number.
