---
name: customer-lifetime-value
group: sales-marketing-crm
description: "Calculate customer lifetime value by cohort or segment (formula or BG/NBD + Gamma-Gamma), compare with CAC and payback. Pick it for acquisition budgets and segment value."
keywords_th: ["มูลค่าตลอดชีพลูกค้า", "คำนวณ CLV", "ต้นทุนการได้ลูกค้า CAC", "ระยะเวลาคืนทุนลูกค้า", "มูลค่าลูกค้าตามกลุ่ม", "ลูกค้าคุ้มค่า", "กำไรต่อลูกค้า"]
keywords_en: ["CLV", "LTV", "CAC payback", "BG/NBD", "Gamma-Gamma", "customer value by cohort", "LTV to CAC ratio", "discounted margin"]
related: ["churn-analysis", "cohort-analysis", "customer-segmentation", "margin-analysis"]
---
# customer-lifetime-value

## When to use
- Setting an acquisition budget and needing CLV:CAC by channel or segment.
- Comparing the long-term value of customer cohorts for a subscription or repeat-purchase business.
- Estimating payback months before scaling a paid campaign.

## When NOT to use
- Explaining why customers leave: use `churn-analysis`.
- Building the segments themselves: use `customer-segmentation`.

## Procedure
1. Confirm the model type (contractual subscription or non-contractual retail), whether value is margin or revenue, the discount rate d and the horizon. Use gross margin, not revenue.
2. Extract transactions (customer_id, date, net revenue, returns, COGS) and reconcile totals to the finance figures before modeling.
3. Build cohorts by first-purchase month and compute the retention curve per cohort.
4. Simple contractual formula: CLV = m x (1+d) / (1+d-r) for margin m per period and retention r, first margin at t=0. Use a finite horizon sum if r is close to 1+d.
5. Non-contractual: fit BG/NBD on frequency, recency and T, then Gamma-Gamma on monetary value. First check that frequency and monetary value are weakly correlated, since Gamma-Gamma assumes independence.
6. Hold out the last period: fit on the calibration window, predict the holdout and compare with actuals.
7. Compute CAC from confirmed spend, then CLV:CAC and payback months = CAC / monthly margin per customer.
8. Run sensitivity on r and d and show the range, not a single point.

## Output
A CLV table by cohort or segment with stated assumptions, CLV:CAC, payback months, a holdout error summary and the sensitivity range.

## Verify
- Predicted holdout purchases and revenue are within the agreed error of actuals.
- Realized margin of old cohorts does not exceed their predicted CLV by a wide gap.
- Margin, not revenue, is used and the customer count ties to the CRM.
