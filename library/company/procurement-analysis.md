---
name: procurement-analysis
group: manufacturing-supply-chain
description: "Analyze purchasing spend by category, vendor and item using spend cube, Pareto, Kraljic and price benchmarks to find savings. Pick it for sourcing strategy and spend reviews."
keywords_th: ["วิเคราะห์การจัดซื้อ", "วิเคราะห์ยอดใช้จ่าย", "หาโอกาสประหยัด", "จัดกลุ่มสินค้าจัดซื้อ", "เปรียบเทียบราคา", "รวมผู้ขาย"]
keywords_en: ["spend analysis", "spend cube", "Kraljic matrix", "maverick spend", "savings opportunity", "total cost of ownership"]
related: ["supplier-evaluation", "purchase-price-variance", "procurement-policy", "vendor-contract-analysis"]
---
# procurement-analysis

## When to use
- Leadership asks where purchasing money goes and which categories offer savings.
- Preparing a sourcing or consolidation plan before supplier negotiations.
- Checking how much spend bypasses approved contracts or catalogs.

## When NOT to use
- Ranking suppliers on quality and delivery: use `supplier-evaluation`.
- Explaining price differences against standard cost: use `purchase-price-variance`.

## Procedure
1. Extract PO lines with vendor, material, category, quantity, unit, price, currency, date, and contract reference. Confirm the period and data source.
2. Clean: merge duplicate vendors (name and tax ID variants), normalize units of measure, convert currency at a stated rate and date.
3. Build the spend cube: category x vendor x period. Reconcile the total to the ledger or AP total; list the gap.
4. Pareto: rank vendors and items by spend and mark the cumulative 80% group.
5. Position categories on a Kraljic matrix (spend impact versus supply risk) to assign strategy: leverage, strategic, bottleneck, routine.
6. Benchmark unit prices for the same item across vendors and over time; flag spread = (max - min) / min.
7. Measure contract compliance = spend on contract / total spend per category.
8. Size each opportunity with a stated method and label it hard saving or cost avoidance.

## Output
A workbook or report with the spend cube, Pareto list, Kraljic placement, price-spread table, compliance rates and a prioritized opportunity list with assumptions.

## Verify
- Total analyzed spend reconciles to the source total within a stated tolerance.
- No vendor appears twice under name variants in the top 20.
- Each savings figure traces to a quantity x price difference that can be recomputed.
