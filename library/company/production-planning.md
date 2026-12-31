---
name: production-planning
group: manufacturing-supply-chain
description: "Build a finite-capacity production schedule from demand, BOM, stock and line capacity, with load and feasibility checks. Pick it for what to make, when and on which line."
keywords_th: ["วางแผนการผลิต", "แผนผลิตหลัก", "จัดตารางการผลิต", "กำลังการผลิต", "วางแผนกำลังการผลิตรายสัปดาห์", "ตารางสายการผลิต", "MPS"]
keywords_en: ["master production schedule", "finite capacity scheduling", "capacity load", "production schedule", "takt time", "changeover", "S&OP"]
related: ["material-requirements-planning", "demand-forecasting", "capacity-planning", "lean-manufacturing"]
---
# production-planning

## When to use
- Sales orders and forecasts must be turned into a weekly master production schedule per line.
- A line is overloaded or idle and you need to rebalance lot sizes and sequence.
- A rush order arrives and you must test its impact on committed orders.

## When NOT to use
- Exploding the schedule into component purchase and work orders: use `material-requirements-planning`.
- Producing the demand numbers themselves: use `demand-forecasting`.

## Procedure
1. Collect inputs and confirm sources: demand by SKU and period, on-hand and in-process stock, open orders, routing with run time and setup time, shifts, calendar and downtime; list what must be confirmed with the plant.
2. Compute net requirement per period: gross demand - projected on-hand - scheduled receipts, plus target safety stock.
3. Set lot sizes (fixed, EOQ-based or lot-for-lot) and round to minimum batch and pack sizes.
4. Compute available capacity per work centre: hours x shifts x utilization x OEE; compute load = sum of (setup + qty x run time per unit).
5. Compare load to capacity per week; where load exceeds 100%, level by pulling production earlier, using overtime, splitting lots or moving orders, and record the trade-off cost.
6. Sequence orders within a week to reduce changeovers (by family, colour or material) while respecting due dates.
7. Check material and tooling availability against the schedule, and mark a frozen horizon (firm window) that cannot change.
8. Flag late orders with days late and the cause.

## Output
A schedule table (SKU, order, line, start, end, quantity), a capacity load chart per work centre and week, and an exceptions list with proposed actions.

## Verify
- Total scheduled quantity per SKU covers net requirement within lot rounding.
- No work centre exceeds capacity in any week after levelling, or the overload is explicitly listed.
- Setup and run times used trace to the routing source, not assumptions.
