---
name: product-analysis
group: business-intelligence-analytics
description: "Assess product and SKU performance with ABC/Pareto, margin, sell-through, attach rate and basket affinity. Use to decide what to promote, bundle, fix or drop."
keywords_th: ["วิเคราะห์สินค้า", "สินค้าขายดี", "ABC analysis", "ตะกร้าสินค้า", "สินค้าขายไม่ออก", "อัตราการคืนสินค้า"]
keywords_en: ["SKU performance", "ABC Pareto", "market basket analysis", "sell-through rate", "attach rate", "product portfolio"]
related: ["promotion-analysis", "inventory-optimization", "margin-analysis", "demand-forecasting"]
---
# product-analysis

## When to use
- Category managers need to know which SKUs generate most revenue and margin and which are the long tail.
- You are checking which products are bought together to design bundles.
- A product shows high returns or low sell-through and needs a data view before a decision.

## When NOT to use
- The question is stock levels and reorder points: use `inventory-optimization`.
- The question is promotion lift: use `promotion-analysis`.

## Procedure
1. Define the product hierarchy (SKU, variant, category, brand) and de-duplicate SKU codes that were renamed or merged.
2. Aggregate units, net revenue, margin and return rate per SKU for a stated period.
3. Run ABC classification on cumulative revenue share (commonly A to 80%, B to 95%, C remainder) and cross it with margin.
4. Compute sell-through = units sold / (units sold + ending stock) and mark SKUs with stockouts, since stockouts censor true demand.
5. For basket analysis, compute support, confidence and lift; lift = P(A and B) / (P(A) x P(B)); require a minimum support threshold.
6. Check cannibalization and launch-age effects by comparing new SKUs with the ones they replaced.
7. Assign each SKU an action: promote, bundle, reprice, fix quality, or delist, with the supporting metric.
8. Visualize the portfolio as a revenue versus margin scatter.

## Output
A SKU scorecard (units, net revenue, margin %, return %, ABC class, sell-through, action), a basket-rules table with support, confidence and lift, and a portfolio chart.

## Verify
- SKU revenue totals reconcile to the sales total for the period.
- ABC cumulative shares reach exactly 100% and class boundaries are stated.
- Rules with high lift also meet the minimum support threshold, so they are not noise.
