---
name: scrap-analysis
group: manufacturing-supply-chain
description: "Quantify scrap by cause, cost and BOM scrap factor, separating normal from abnormal loss. Use when scrap rate rises or BOM allowances need re-basing."
keywords_th: ["วิเคราะห์ของเสีย", "อัตราสแครป", "เศษวัสดุ", "ต้นทุนของเสีย", "ค่า scrap ใน BOM", "พาเรโตสาเหตุของเสีย"]
keywords_en: ["scrap rate", "abnormal scrap", "scrap cost", "BOM scrap factor", "Pareto of causes", "material balance"]
related: ["yield-analysis", "defect-analysis", "root-cause-analysis", "quality-control"]
---
# scrap-analysis

## When to use
- Monthly scrap rate on a line exceeds target and a ranked cause breakdown is needed.
- BOM scrap allowance looks out of line with actual consumption and needs re-basing.
- Finance asks for the cost of abnormal scrap on a work order family before a variance review.

## When NOT to use
- Output ratio across process steps with no cause detail: use `yield-analysis`.
- Finding the mechanism behind one specific defect: use `root-cause-analysis`.

## Procedure
1. Confirm scope: plant, period, product family, unit of measure, and where scrap is posted (confirm the ERP or MES export with the data owner).
2. Compute scrap rate = scrap qty / (good qty + scrap qty) per work order, line and shift.
3. Reconcile the material balance: issued = good output + scrap + WIP change; list any unexplained gap.
4. Split normal scrap (allowed in BOM/routing) from abnormal scrap (excess over allowance).
5. Value scrap: qty x (material cost + conversion cost accrued up to the scrap operation) - salvage or rework recovery.
6. Build a Pareto by cause code, operation, machine, material lot and shift; mark causes making up about 80% of cost.
7. Compare actual scrap % with the BOM scrap factor; propose a new factor only with n orders and spread stated.
8. Draft actions with owner, expected reduction, and effect on capacity, safety and quality.

## Output
A workbook or table with scrap summary, Pareto, cost valuation, BOM factor comparison, and a ranked action list with stated assumptions.

## Verify
- The material balance closes within the agreed tolerance.
- Cause-coded scrap sums to total scrap, and the unclassified share is reported.
- Valuation uses the same cost version that finance reports use.
