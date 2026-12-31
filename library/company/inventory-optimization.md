---
name: inventory-optimization
group: manufacturing-supply-chain
description: "Optimize stock levels across SKUs with ABC/XYZ classes, EOQ, reorder points and turns, cutting excess while holding service level. Pick it for portfolio-wide inventory policy."
keywords_th: ["ลดสต็อกส่วนเกิน", "ปรับระดับสต็อก", "จุดสั่งซื้อซ้ำ", "จัดกลุ่ม ABC", "ปริมาณสั่งซื้อประหยัด", "อัตราหมุนเวียนสินค้าคงคลัง"]
keywords_en: ["ABC XYZ classification", "EOQ", "reorder point", "inventory turns", "days of supply", "excess and obsolete stock"]
related: ["safety-stock-calculation", "inventory-model", "demand-forecasting", "warehouse-optimization"]
---
# inventory-optimization

## When to use
- Stock is high but stockouts still occur, and you need a per-SKU policy (min, max, reorder point, order quantity).
- You must segment hundreds of SKUs by value and demand variability before choosing a policy.
- Management wants a turns or days-of-supply target with a quantified working-capital effect.

## When NOT to use
- Only the buffer quantity for one item is needed: use `safety-stock-calculation`.
- Task is forecasting future demand itself: use `demand-forecasting`.

## Procedure
1. Collect per SKU: on-hand, on-order, unit cost, lead time, demand history, MOQ, lot size, shelf life. Confirm units of measure and period basis.
2. Classify ABC by annual consumption value (cumulative share; confirm the cut-offs with the user) and XYZ by coefficient of variation CV = sigma/mean.
3. Compute EOQ = sqrt(2*D*S/H), with H = holding rate x unit cost. Confirm ordering cost S and holding rate with finance; do not assume them.
4. Compute reorder point = average daily demand x lead time + safety stock.
5. Apply constraints: MOQ, pack size, storage capacity, shelf life, production capacity. Round EOQ to feasible lots.
6. Baseline versus proposal: turns = COGS / average inventory; days of supply = on-hand / daily demand; value released = old minus new average stock x cost.
7. Flag slow movers and obsolete stock separately; do not mix them into the policy.
8. Record every assumption and its source.

## Output
A per-SKU table (class, policy, ROP, order quantity, target stock, rationale), a before/after summary of turns and inventory value, and an assumptions list.

## Verify
- Class shares sum to 100% and the A-class value share matches the source data.
- Recomputing EOQ and ROP for three sample SKUs by hand matches the table.
- Proposed stock never exceeds storage capacity or shelf-life limits.
