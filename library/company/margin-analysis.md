---
name: margin-analysis
group: spreadsheet-financial-modeling
description: "Calculates gross, contribution, and operating margins by product, customer, or channel and explains changes via price, volume, and mix. Use to find what drives profitability."
keywords_th: ["วิเคราะห์อัตรากำไร", "กำไรขั้นต้น", "margin ต่อสินค้า", "มาร์จิ้น", "ส่วนต่างกำไร", "กำไรต่อลูกค้า", "ราคาปริมาณมิกซ์"]
keywords_en: ["gross margin", "contribution margin", "markup vs margin", "price volume mix", "margin bridge", "product profitability", "net revenue"]
related: ["profitability-analysis", "costing-analysis", "variance-analysis", "break-even-analysis"]
---
# margin-analysis

## When to use
- Management asks why gross margin fell from one quarter to the next.
- Sales wants margin by product line or customer before agreeing a discount.
- Someone quoted a markup percentage and the team needs the equivalent margin.

## When NOT to use
- Detailed cost build-up of a single product: use `costing-analysis`.
- Volume at which profit becomes zero: use `break-even-analysis`.

## Procedure
1. Confirm the margin definitions and period; use net revenue (after discounts, returns, rebates) as the denominator.
2. Pull revenue and cost by segment (product, customer, channel) and reconcile segment totals to the income statement.
3. Compute gross margin % = (revenue - COGS) / revenue, contribution margin % = (revenue - variable costs) / revenue, and operating margin % = operating profit / revenue.
4. Convert between markup and margin: margin = markup / (1 + markup), markup = margin / (1 - margin).
5. Build a margin bridge between two periods: price effect = (new price - old price) x new volume, volume effect = (new volume - old volume) x old margin per unit, and mix effect from changes in the segment share; state any residual.
6. Rank segments by margin and by absolute profit, and flag negative or sharply declining ones.
7. Note cost allocations that could distort segment margins.

## Output
A segment margin table (revenue, cost, margin value, margin %), a period-over-period bridge with price, volume, mix, and residual, and a short ranked list of findings.

## Verify
- Segment revenue and cost sum to the reported totals.
- Bridge effects add up exactly to the total margin change.
- Margin % never exceeds 100%, and a recomputed markup/margin conversion round-trips.
