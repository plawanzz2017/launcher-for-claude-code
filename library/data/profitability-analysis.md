---
name: profitability-analysis
group: business-intelligence-analytics
description: "Calculate gross, contribution and net margin by product, customer or channel with traceable cost allocation. Use to find what actually makes or loses money."
keywords_th: ["วิเคราะห์ความสามารถในการทำกำไร", "กำไรขั้นต้น", "มาร์จิ้นรายสินค้า", "ต้นทุนต่อลูกค้า", "การปันส่วนต้นทุน", "สินค้าขาดทุน"]
keywords_en: ["gross margin", "contribution margin", "cost allocation", "cost to serve", "customer profitability", "margin waterfall"]
related: ["margin-analysis", "activity-based-costing", "profit-center-analysis", "break-even-analysis"]
---
# profitability-analysis

## When to use
- Management asks which products or customers are unprofitable after discounts and returns.
- You need contribution margin by channel including logistics and payment fees.
- Overhead must be allocated to product lines and the result reconciled to the P&L.

## When NOT to use
- Only price and cost margin trends are needed: use `margin-analysis`.
- Costs must be assigned by activity drivers in depth: use `activity-based-costing`.

## Procedure
1. Define the profit level: gross margin = (net revenue - COGS) / net revenue; contribution = net revenue - variable costs; net = after allocated overhead.
2. Build net revenue: invoiced less discounts, rebates, returns and credit notes, excluding VAT.
3. Map COGS to the same grain (SKU, customer, channel); confirm costing method (standard, moving average, actual) with Finance.
4. Identify direct versus shared costs; allocate shared costs using stated drivers (revenue, units, orders, weight) and document each.
5. Add cost-to-serve items: freight, handling, payment fees, support hours.
6. Reconcile the total of all segments to the general ledger or income statement for the same period; explain any gap.
7. Rank segments, test sensitivity of the ranking to the allocation driver, and build a margin waterfall.
8. Flag negative-margin items that are strategic or temporary before recommending exit.

## Output
A margin table by chosen dimension (revenue, COGS, gross, contribution, net, margin %), a waterfall chart, an allocation-method note and ranked recommendations.

## Verify
- Segment totals reconcile to the P&L within a stated tolerance.
- Margin percentages use net revenue as denominator consistently.
- Rankings of top and bottom items hold under an alternative allocation driver.
