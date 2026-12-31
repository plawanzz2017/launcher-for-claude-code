---
name: warehouse-optimization
group: manufacturing-supply-chain
description: "Improve slotting, storage utilization and pick paths using item velocity and cube data. Use when a warehouse has congestion, long picks or poor space use."
keywords_th: ["ปรับปรุงคลังสินค้า", "จัดตำแหน่งจัดเก็บ", "เส้นทางหยิบสินค้า", "ใช้พื้นที่คลัง", "จัดกลุ่ม ABC", "ความแม่นยำสต็อก"]
keywords_en: ["slotting optimization", "ABC velocity analysis", "pick path", "space utilization", "dock-to-stock", "cycle count accuracy"]
related: ["inventory-optimization", "plant-layout", "safety-stock-calculation", "logistics-planning"]
---
# warehouse-optimization

## When to use
- Pickers travel long distances because fast movers sit far from the dock.
- Storage positions are full yet cube utilization is low or receipts wait on the dock.
- A production line needs a re-planned staging area for BOM components.

## When NOT to use
- Setting reorder points and stock levels: use `safety-stock-calculation`.
- Factory floor and machine arrangement: use `plant-layout`.

## Procedure
1. Gather SKU master (dimensions, weight, pack), 6-12 months of pick lines, receipts, location map and constraints (confirm the WMS or ERP export).
2. Classify SKUs ABC by pick frequency and by volume; add cube-per-order-line.
3. Measure the baseline: occupied positions / available positions, cube utilization, picks per labour hour, dock-to-stock time, location accuracy from cycle counts.
4. Redesign slotting: fast movers near dock at ergonomic height, heavy items low, affinity items together, respecting FIFO/FEFO and hazardous-goods segregation.
5. Match storage type to unit load; check rack load capacity, aisle width and equipment turning radius against vendor data.
6. Estimate travel distance before and after using a pick-path model on sampled orders.
7. Plan a phased relocation that does not stop shipping.
8. Compute payback: labour hours saved x rate vs move cost.

## Output
A slotting table (SKU, class, new location), baseline vs target KPIs, relocation plan and savings estimate.

## Verify
- Every SKU fits its new location by dimension and weight.
- Travel-distance savings come from the same order sample before and after.
- Capacity at peak inventory still fits after reslotting.
