---
name: revenue-analysis
group: business-intelligence-analytics
description: "Break revenue into price, volume, mix, customer and channel drivers, including recurring revenue bridges. Use to explain revenue changes or concentration risk."
keywords_th: ["วิเคราะห์รายได้", "รายได้ตามช่องทาง", "ราคา ปริมาณ มิกซ์", "MRR", "รายได้กระจุกตัว", "ลูกค้ารายใหญ่"]
keywords_en: ["revenue drivers", "MRR bridge", "ARPU", "revenue concentration", "net revenue", "price volume mix"]
related: ["sales-forecast", "variance-analysis", "trend-analysis", "pricing-strategy"]
---
# revenue-analysis

## When to use
- Leadership asks why quarterly revenue grew while order count fell.
- A subscription business needs an MRR bridge of new, expansion, contraction and churn.
- You must check dependence on the top 10 customers or one channel.

## When NOT to use
- Future revenue projections are requested: use `sales-forecast`.
- Budget-versus-actual explanations are requested: use `variance-analysis`.

## Procedure
1. Fix the revenue definition: gross versus net of discounts and returns, excluding VAT, invoiced versus recognized, currency and FX rate basis.
2. Pull the transaction grain (order line or invoice line) and reconcile its total to the general ledger revenue accounts.
3. Compute core ratios: revenue = volume x average price; ARPU = revenue / active customers; AOV = revenue / orders.
4. Run price-volume-mix: volume effect = (V1 - V0) x P0; price effect = (P1 - P0) x V1; split mix at product level.
5. For recurring revenue, build the bridge: opening MRR + new + expansion - contraction - churn = closing MRR.
6. Measure concentration: share of top 1, 5, 10 customers and a Pareto cumulative curve.
7. Cut by channel, region and product; flag one-off items (bulk deals, backdated credits).
8. Summarize drivers in order of contribution with decisions to take.

## Output
A revenue driver report: reconciled total, PVM table, MRR bridge if relevant, concentration table, channel and product cuts, and a ranked driver summary.

## Verify
- Price, volume and mix effects sum exactly to the total revenue change.
- Opening plus movements equals closing MRR with no residual.
- Reconciled revenue matches the ledger for the same period and currency.
