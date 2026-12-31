---
name: sap-product-costing
group: erp-sap-enterprise-systems
description: "Analyze SAP product cost estimates: BOM and routing roll-up, cost components, costing variant settings, price release and cost run results. Use to explain or validate a material's cost estimate."
keywords_th: ["วิเคราะห์ต้นทุนสินค้า SAP", "ประมาณการต้นทุน", "cost estimate", "ส่วนประกอบต้นทุน", "CK11N", "ต้นทุนมาตรฐานสินค้า", "ราคาต้นทุนวัสดุ"]
keywords_en: ["product cost estimate", "KEKO KEPH", "cost component split", "costing variant", "CK11N CK40N", "costing run", "unit cost rollup"]
related: ["sap-standard-costing", "sap-actual-costing", "production-cost-analysis", "sap-bom-analysis"]
---
# sap-product-costing

## When to use
- Explain what drives a material's unit cost estimate (materials, activities, overhead).
- Compare two cost estimates or two costing runs and attribute the difference.
- Check that BOM, routing and activity prices produce the cost the estimate shows.

## When NOT to use
- Variance calculation and settlement of orders: use `sap-standard-costing`.
- Period-end actual cost and material ledger: use `sap-actual-costing`.

## Procedure
1. Confirm release, plant, costing variant, valuation variant, costing version, costing date and quantity structure date; these must be identical when comparing.
2. Read the estimate header from KEKO (status, lot size, dates) and items/components from the related items tables and KEPH; confirm table names in the system.
3. Check the estimate status and that it was not already marked or released unexpectedly (CK13N for display).
4. Recompute materials cost: sum of (BOM component quantity x valuation price) per the valuation variant strategy; sum of operation time x activity price for activities.
5. Apply the costing sheet overhead percentages to the base to obtain overhead; verify the base assignment.
6. Divide by costing lot size to get unit cost; check the price unit (PEINH) before comparing with MBEW.
7. Reconcile the sum of cost components (KEPH) to the total estimate; the split must be complete.
8. For cost runs (CK40N), list materials with errors or missing prices separately.

## Output
A cost breakdown table by cost component and item, a difference analysis between two estimates, and an exception list with causes.

## Verify
- Cost components sum exactly to the estimate total.
- Unit cost matches the recomputation at the same PEINH.
- Both compared estimates share the same variant, version and date.
