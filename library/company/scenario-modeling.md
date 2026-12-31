---
name: scenario-modeling
group: spreadsheet-financial-modeling
description: "Build base/upside/downside scenarios in a spreadsheet model with a single selector cell and a side-by-side comparison. Use when assumptions must flip together and results be compared."
keywords_th: ["สถานการณ์จำลอง", "แบบจำลองสถานการณ์", "กรณีดี กรณีแย่", "เปรียบเทียบสมมติฐาน", "โมเดลการเงิน", "ตัวเลือกสถานการณ์"]
keywords_en: ["base case", "upside downside", "scenario selector", "scenario manager", "assumption sets", "case comparison"]
related: ["what-if-analysis", "sensitivity-analysis", "financial-model-builder", "forecasting-model"]
---
# scenario-modeling

## When to use
- A budget or valuation model needs base, upside and downside cases driven by one switch.
- Management wants to compare how revenue, EBITDA and cash change when several assumptions move together.
- An existing model has hard-coded inputs scattered across sheets and must be restructured into scenario-driven inputs.

## When NOT to use
- Flexing one variable at a time to rank drivers: use `sensitivity-analysis`.
- Comparing actuals against budget: use `variance-analysis`.

## Procedure
1. Confirm with the user: output metrics, period range, currency, units, and how many cases are required.
2. Create an Assumptions sheet with one row per driver and one column per case. List drivers such as growth %, price, unit cost, headcount and capex.
3. Add a selector cell with data validation (list 1 to 3) and a live column using `=INDEX(D5:F5,$C$2)`. Every model formula must reference the live column only.
4. Search the calculation sheets for hard-coded numbers inside formulas and replace them with links to Assumptions.
5. Build a comparison table that shows each case side by side. Use a one-variable Data Table on the selector cell, or paste values from each run and label them as static.
6. Add integrity checks that must be 0 in every case: balance sheet (assets minus liabilities minus equity), cash roll-forward, and sum of segments minus total.
7. Write a short note per case that names the changed drivers and the size of the effect on the key outputs.

## Output
A workbook with an Assumptions sheet, a selector cell, a live model, a three-case comparison table, a Checks block and a one-page summary of case differences.

## Verify
- Switch through every case and confirm that all check cells stay 0.
- Set all cases equal and confirm that the outputs are identical.
- Confirm that no formula outside Assumptions contains a typed-in driver value.
