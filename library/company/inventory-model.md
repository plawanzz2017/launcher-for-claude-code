---
name: inventory-model
group: spreadsheet-financial-modeling
description: "Build a spreadsheet inventory model with stock roll-forward, EOQ, safety stock, reorder point and turns. Use to plan replenishment and measure stock levels per SKU."
keywords_th: ["โมเดลสินค้าคงคลัง", "จุดสั่งซื้อซ้ำ", "สต็อกสำรอง", "ปริมาณสั่งซื้อที่ประหยัด", "หมุนเวียนสินค้า", "ยอดคงเหลือสินค้า", "วางแผนสต็อก"]
keywords_en: ["EOQ", "reorder point", "safety stock", "inventory turns", "days inventory outstanding", "stock roll-forward", "SKU planning"]
related: ["inventory-optimization", "safety-stock-calculation", "demand-forecasting", "material-requirements-planning"]
---
# inventory-model

## When to use
- A business needs a per-SKU view of opening stock, receipts, issues and closing stock by period.
- Reorder points and order quantities must be calculated from demand and lead time.
- Management asks for inventory turns, days on hand and the value of slow-moving stock.

## When NOT to use
- Optimizing a whole warehouse layout or slotting: use `warehouse-optimization`.
- Forecasting future demand itself: use `demand-forecasting`.

## Procedure
1. Confirm with the user: SKU list, period grain, valuation method (FIFO or weighted average), lead time source, target service level and holding cost basis.
2. Clean the inputs: unique SKU keys, consistent units of measure, no negative stock, and dates inside the model window.
3. Build the roll-forward: opening + receipts - issues = closing. Link each period opening to the prior closing.
4. Compute average daily demand d and its standard deviation sigma. Then reorder point = d x L + safety stock, with safety stock = z x sigma x SQRT(L). Take z from NORM.S.INV(service level).
5. Compute EOQ = SQRT(2 x D x S / H), where D is annual demand, S is cost per order and H is annual holding cost per unit. Confirm S and H with the user.
6. Compute turns = COGS / average inventory, and days on hand = 365 / turns. Flag items with no movement beyond a stated number of days.
7. Add an exceptions list: stock below reorder point, negative balances, and stock above a maximum.

## Output
A workbook with an Inputs sheet, a per-SKU parameter table (ROP, safety stock, EOQ), a period roll-forward, a KPI summary and an exceptions list.

## Verify
- Closing stock equals physical or ledger stock for the last closed period.
- Inventory value on the model equals the general ledger inventory balance.
- Safety stock rises when lead time or service level rises.
