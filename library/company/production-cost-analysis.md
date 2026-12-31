---
name: production-cost-analysis
group: manufacturing-supply-chain
description: "Break down production cost per unit into material, labor and overhead with yield and scrap effects, and compare actual to standard. Pick it for product costing and margin reviews."
keywords_th: ["วิเคราะห์ต้นทุนการผลิต", "ต้นทุนต่อหน่วย", "ต้นทุนวัตถุดิบแรงงานโสหุ้ย", "ผลต่างต้นทุนมาตรฐาน", "ต้นทุนของเสีย", "ลดต้นทุนผลิต"]
keywords_en: ["unit cost breakdown", "BOM cost roll-up", "overhead absorption rate", "cost per good unit", "standard vs actual cost", "conversion cost"]
related: ["cost-accounting", "sap-product-costing", "yield-analysis", "scrap-analysis"]
---
# production-cost-analysis

## When to use
- You need cost per unit for a product or line, split into material, labor and overhead.
- Actual cost exceeds standard and the reason (usage, rate, efficiency, volume) is unknown.
- Evaluating how a yield or scrap improvement changes unit cost.

## When NOT to use
- Pure ledger-side costing method design: use `cost-accounting`.
- Price-only deviation of purchased materials: use `purchase-price-variance`.

## Procedure
1. Gather BOM with quantities and scrap allowances, routing with run and setup times, work-center rates, and production orders with actual consumption and confirmed output.
2. Roll up material cost = sum(component quantity x price) including scrap allowance. Check the BOM revision and effective date.
3. Labor cost = standard hours x labor rate; add setup time spread over lot size.
4. Overhead absorption rate = budgeted overhead / budgeted driver (labor hours or machine hours). Confirm the driver with the user.
5. Cost per good unit = total cost of order / good output, so scrap and rework raise unit cost directly.
6. Variances against standard: material price, material usage, labor rate, labor efficiency, overhead spending and volume. Show each with sign convention.
7. Run sensitivity on yield, lot size and input price changes.
8. Reconcile totals to the ledger or cost report and list unexplained residuals.

## Output
A cost sheet per product (material, labor, overhead, scrap, unit cost), a variance table, a sensitivity table, and a list of cost-reduction hypotheses with the evidence behind each.

## Verify
- Sum of components equals total order cost, and the variances sum to actual minus standard.
- Output quantity used in the divisor is good units, not total started.
- Totals reconcile to the ledger within a stated tolerance.
