---
name: activity-based-costing
group: finance-accounting-audit
description: "Allocate overhead to products or customers through activity cost pools and cost drivers, including time-driven ABC. Pick it when volume-based allocation distorts product cost."
keywords_th: ["ต้นทุนฐานกิจกรรม", "ตัวผลักดันต้นทุน", "ศูนย์รวมต้นทุนกิจกรรม", "ปันส่วนค่าโสหุ้ย", "ต้นทุนต่อลูกค้า", "ต้นทุนผลิตภัณฑ์บิดเบือน"]
keywords_en: ["ABC costing", "cost driver", "activity cost pool", "TDABC", "overhead allocation", "cost-to-serve", "product cost distortion"]
related: ["cost-accounting", "costing-analysis", "profitability-analysis", "production-cost-analysis"]
---
# activity-based-costing

## When to use
- Low-volume, complex products look profitable under labour-hour allocation, but staff suspect they consume more support.
- Cost-to-serve analysis by customer or channel is needed.
- A shared-service department's costs must be charged out by usage.

## When NOT to use
- Simple single-product costing or overhead rates by one base: use `cost-accounting`.
- Product or customer margin reporting without re-allocating cost: use `profitability-analysis`.

## Procedure
1. Confirm the period, the cost objects (product, customer, channel), and the overhead cost centres to be re-allocated.
2. Tie the overhead pool total to the GL before starting; this is the control total.
3. Identify activities (setups, purchase orders, inspections, deliveries) from interviews or process data. Merge activities that share a driver.
4. Assign resource costs to activities using documented first-stage drivers (headcount, floor area, time share). Record the evidence for each.
5. Choose a second-stage driver per activity: rate = activity cost ÷ practical driver volume. Note whether practical or budgeted capacity is used. With time-driven ABC, use minutes per event and cost per capacity minute, which gives idle capacity cost.
6. Apply rates to driver consumption per cost object from source data.
7. Compare the ABC result with the existing method per object, and explain the shifts greater than the agreed threshold.
8. Record unused-capacity cost separately and do not push it to products.

## Output
An activity dictionary, a first-stage allocation matrix, a driver rate table, per-object cost comparison (old vs ABC), and an assumptions log.

## Verify
- Total allocated plus unused capacity equals the overhead control total.
- Driver volumes tie to source systems such as purchase order counts or setup logs.
- The sum of cost differences across all objects between methods is zero.

## Limits
This is not accounting advice. Allocations are estimates based on assumptions. Using ABC for statutory inventory valuation or pricing commitments needs sign-off from a qualified accountant.
