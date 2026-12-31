---
name: material-requirements-planning
group: manufacturing-supply-chain
description: "Run MRP logic: explode the BOM from the production plan, net against stock and receipts, and produce time-phased planned orders. Pick it for what to buy or make and when."
keywords_th: ["วางแผนความต้องการวัสดุ", "คำนวณ MRP", "ระเบิด BOM", "แผนสั่งซื้อวัตถุดิบ", "ความต้องการสุทธิ", "ใบสั่งซื้อแผน", "lead time จัดซื้อ"]
keywords_en: ["MRP explosion", "net requirements", "planned order release", "lead time offset", "BOM explosion", "lot sizing", "pegging"]
related: ["production-planning", "bill-of-materials", "safety-stock-calculation", "inventory-optimization"]
---
# material-requirements-planning

## When to use
- A master production schedule exists and you need component purchase and production orders with dates.
- A BOM or lead time changed and you need to see the impact on shortages.
- Buyers ask which materials will run short in the next 8 weeks and which orders drive it.

## When NOT to use
- Deciding the finished-goods schedule and line loading: use `production-planning`.
- Validating BOM structure and data errors: use `bom-validation`.

## Procedure
1. Gather inputs: MPS by period, multi-level BOM with quantity per and scrap/yield factor, on-hand, allocated stock, open POs and work orders, lead times, lot-size rules, safety stock. Confirm unit-of-measure consistency.
2. Compute low-level codes so each item is netted only after all its parents.
3. Per item and period, gross requirement = parent planned order releases x quantity per (adjusted for scrap) + independent demand.
4. Project on-hand: previous on-hand + scheduled receipts - gross requirement. Net requirement = max(0, gross - projected on-hand - receipts + safety stock).
5. Apply the lot-sizing rule (lot-for-lot, fixed order quantity, period order quantity, min/multiple).
6. Offset the planned order receipt by lead time to get the planned order release date; check against today for past-due releases.
7. Run pegging to link each planned order to its demand source, and generate action messages: release, expedite, de-expedite, cancel.
8. Record circular BOMs, missing lead times and zero-yield items as data exceptions rather than guessing values.

## Output
A time-phased MRP table per item (gross, receipts, projected on-hand, net, planned receipt, planned release), a shortage list and action messages for buyers and planners.

## Verify
- Projected on-hand never goes negative without a planned receipt covering it.
- A parent's planned release quantity times quantity per reconciles to each child's gross requirement.
- No planned release falls before today unless flagged as past-due.
