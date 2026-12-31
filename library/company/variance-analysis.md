---
name: variance-analysis
group: spreadsheet-financial-modeling
description: "Compare actual against budget or prior period and explain the gap by price, volume and mix with favorable/unfavorable flags. Use for monthly management reporting and month-end reviews."
keywords_th: ["วิเคราะห์ผลต่าง", "งบประมาณกับจริง", "ผลต่างราคา ปริมาณ", "เกินงบ", "ผลต่างที่เป็นผลดี", "รายงานผลต่างประจำเดือน"]
keywords_en: ["budget vs actual", "price volume mix", "favorable unfavorable", "variance bridge", "materiality threshold", "flux analysis"]
related: ["purchase-price-variance", "budget-control", "management-accounting", "margin-analysis"]
---
# variance-analysis

## When to use
- Month-end actual versus budget by cost center, product or account needs explaining.
- Revenue changed against last year and management wants the split into price, volume and mix.
- A variance report must flag only the lines above a materiality threshold.

## When NOT to use
- Purchase price variance on standard cost in SAP: use `purchase-price-variance`.
- Tying two data sources together: use `reconciliation`.

## Procedure
1. Confirm with the user: comparison basis (budget, forecast or prior year), period, sign convention, and materiality (amount and percent).
2. Align both datasets on the same keys and period. Check that the totals of each source equal the ledger or the report they came from.
3. Compute variance as Actual minus Budget. Flag favorable or unfavorable by line type: higher revenue is favorable, higher cost is unfavorable.
4. Compute percent as variance divided by ABS(budget), wrapped in IFERROR to handle a zero budget.
5. For revenue or cost drivers, decompose: price variance = (actual price minus budget price) times actual quantity; volume variance = (actual quantity minus budget quantity) times budget price; mix is the remainder, shown separately.
6. Filter the lines that breach materiality and draft one explanation per line. Mark each explanation as confirmed or as needing an owner's input.
7. Build a bridge from budget total to actual total by driver.

## Output
A variance table with amount, percent and F/U flag, a price/volume/mix decomposition, a bridge, and a list of material lines with owner comments.

## Verify
- Price plus volume plus mix equals the total variance for each line.
- The sum of line variances equals the variance of the grand total.
- The sign flags agree with the stated convention on a sample of revenue and cost lines.
