---
name: cost-accounting
group: finance-accounting-audit
description: "Compute product and job costs: absorption vs variable costing, overhead rates, standard vs actual variances, and inventory valuation. Pick it for unit cost and COGS questions."
keywords_th: ["บัญชีต้นทุน", "ต้นทุนต่อหน่วย", "ต้นทุนมาตรฐาน", "การปันส่วนค่าใช้จ่ายการผลิต", "ต้นทุนสินค้าที่ขาย", "ต้นทุนงานสั่งทำ", "ส่วนต่างต้นทุน"]
keywords_en: ["unit cost", "overhead absorption", "COGS", "job costing", "process costing", "standard cost variance", "inventory valuation"]
related: ["costing-analysis", "production-cost-analysis", "sap-product-costing", "activity-based-costing"]
---
# cost-accounting

## When to use
- Building a unit cost for a product or job from materials, labour and overhead.
- Explaining the gap between standard and actual cost for a period.
- Preparing cost of goods manufactured and COGS for the close.

## When NOT to use
- Costs driven by activities rather than volume bases: use `activity-based-costing`.
- SAP costing runs and cost-estimate analysis: use `sap-product-costing`.

## Procedure
1. Confirm the period, costing method (job, process, standard) and inventory valuation basis (FIFO or weighted average). Confirm the reporting framework with the company.
2. Separate direct materials, direct labour and manufacturing overhead. Tie each total to the GL or cost-centre report.
3. Compute the overhead rate: budgeted overhead ÷ budgeted allocation base (machine hours or direct labour hours). Apply it to actual base units.
4. Calculate under- or over-absorbed overhead: actual overhead − applied overhead.
5. For process costing, convert WIP to equivalent units, then cost per equivalent unit = costs ÷ equivalent units, kept per cost element.
6. Compute variances: material price = (AP − SP) × actual qty; material usage = (AQ − SQ) × SP; labour rate and efficiency likewise; overhead spending and volume.
7. Roll up: opening WIP + costs added − closing WIP = cost of goods manufactured. Then add opening finished goods and subtract closing finished goods to get COGS.
8. List exceptions: negative inventory, zero-quantity costs, unusually large variances.

## Output
A cost sheet per product or job, an overhead absorption schedule, a variance table with favourable/adverse flags, and a COGS roll-forward.

## Verify
- Total costs allocated to products plus the unabsorbed amount equal total GL costs.
- The inventory roll-forward opening + additions − relief = closing, tied to the stock ledger.
- Price variance plus usage variance equals total material variance.

## Limits
This is not accounting or audit advice. Inventory valuation and capitalization decisions need a qualified accountant, and may need external auditor agreement under the applicable standard.
