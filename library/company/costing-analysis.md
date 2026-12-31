---
name: costing-analysis
group: spreadsheet-financial-modeling
description: "Computes product or service unit cost by separating direct, indirect, fixed, and variable costs and allocating overhead. Use for cost build-ups, pricing inputs, and cost reviews."
keywords_th: ["วิเคราะห์ต้นทุน", "ต้นทุนต่อหน่วย", "การปันส่วนค่าใช้จ่ายการผลิต", "ต้นทุนผันแปร ต้นทุนคงที่", "คำนวณต้นทุนสินค้า", "ต้นทุนทางตรงทางอ้อม"]
keywords_en: ["unit cost", "cost allocation", "overhead absorption rate", "absorption costing", "variable costing", "cost build-up", "direct indirect cost"]
related: ["cost-accounting", "activity-based-costing", "production-cost-analysis", "margin-analysis"]
---
# costing-analysis

## When to use
- A manufacturer needs the full cost per unit of each product to support pricing.
- Management wants to know how much of total overhead should be charged to each department or service.
- A cost increase must be traced to materials, labour, or overhead.

## When NOT to use
- Activity-driver based allocation across many activities: use `activity-based-costing`.
- Profitability by product after revenue: use `margin-analysis`.

## Procedure
1. Confirm the costing basis (absorption or variable), period, and cost objects (product, job, department); list unconfirmed items.
2. Classify every cost line: direct material, direct labour, manufacturing overhead, selling and admin; and fixed vs variable.
3. Choose allocation bases for overhead (direct labour hours, machine hours, units) and compute the rate = total overhead / total base.
4. Allocate service department costs to producing departments before applying rates, using a stated method (direct or step-down).
5. Compute unit cost = (direct material + direct labour + overhead absorbed) / units produced; under variable costing, exclude fixed overhead from the unit cost.
6. Compare absorbed overhead to actual overhead and show under- or over-absorption.
7. Reconcile total cost assigned to cost objects to the ledger total for the period.

## Output
A cost table per cost object with direct and indirect components, overhead rates and bases, unit costs, an under/over-absorption line, a reconciliation to the ledger, and a short note on assumptions.

## Verify
- Sum of costs allocated to all cost objects equals total cost in the source ledger.
- Unit cost multiplied by units reproduces total product cost.
- Changing the allocation base changes the split between objects but not the total.
