---
name: pricing-strategy
group: sales-marketing-crm
description: "Set or revise prices using cost, competitor and value anchors, estimate price elasticity, and model margin and volume scenarios. Pick it for list prices, tiers and price changes."
keywords_th: ["กลยุทธ์การตั้งราคา", "ความยืดหยุ่นของราคา", "ปรับราคาสินค้า", "ราคาแพ็กเกจ", "ราคาเทียบคู่แข่ง", "จุดคุ้มทุนราคา", "ตั้งราคาตามมูลค่า"]
keywords_en: ["price elasticity", "price optimization", "cost-plus pricing", "value-based pricing", "tiered pricing", "Van Westendorp", "price increase impact", "good-better-best"]
related: ["margin-analysis", "promotion-analysis", "break-even-analysis", "competitor-analysis"]
---
# pricing-strategy

## When to use
- Choosing a launch price or a new tier structure for a product or service.
- Estimating the volume and profit effect of a 5 to 10 percent price increase.
- Checking that list prices stay above a floor margin after channel fees and VAT.

## When NOT to use
- Measuring realized margins after the fact: use `margin-analysis`.
- Judging a temporary discount event: use `promotion-analysis`.

## Procedure
1. Confirm unit cost, fixed costs, floor margin, channels, and whether shown prices include VAT (confirm the applicable rate).
2. Build three anchors: cost-plus, competitor prices (record source and date for each) and value-based price from customer benefit.
3. Estimate elasticity with a log-log regression: ln(Q) = a + e x ln(P) + controls for seasonality and promo flags. Check the confidence interval and that price actually varied enough in the data.
4. If e < -1, the Lerner rule gives the profit-maximizing markup (P - C) / P = -1 / e. If e is between -1 and 0, the rule does not apply and the price is constrained by other limits.
5. Compute unit contribution = P - variable cost, and break-even volume = fixed cost / unit contribution.
6. Tabulate scenarios at -10, -5, 0, +5, +10 percent: volume from elasticity, revenue, contribution and margin.
7. With no price history, run a Van Westendorp survey to get the acceptable price range.
8. Flag legal items for review (price display rules, resale price restrictions) without asserting them.

## Output
A pricing recommendation with the three anchors, elasticity estimate with interval, a scenario table, the chosen price or tier ladder, and a list of assumptions to confirm.

## Verify
- Every scenario price stays above the floor margin after fees and VAT.
- The elasticity sign is negative and its interval is reported, not a point estimate alone.
- Baseline scenario revenue matches actual recent revenue.
