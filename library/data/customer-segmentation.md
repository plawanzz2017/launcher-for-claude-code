---
name: customer-segmentation
group: business-intelligence-analytics
description: "Split customers into actionable groups using RFM scoring or clustering such as k-means. Use when you need target groups for marketing, pricing or service tiers."
keywords_th: ["แบ่งกลุ่มลูกค้า", "RFM", "จัดกลุ่มลูกค้า", "คลัสเตอร์ลูกค้า", "ลูกค้า VIP", "กลุ่มเป้าหมายการตลาด"]
keywords_en: ["RFM analysis", "k-means clustering", "customer clusters", "silhouette score", "target audience", "behavioral segments"]
related: ["customer-persona", "cohort-analysis", "churn-analysis", "customer-lifetime-value"]
---
# customer-segmentation

## When to use
- Marketing needs distinct audiences, such as champions, at-risk and dormant buyers.
- You want to know which 20% of customers drive most revenue and how they differ.
- A service tier or pricing plan needs data-based customer groups.

## When NOT to use
- You need qualitative personas from interviews: use `customer-persona`.
- You track one acquisition group over time: use `cohort-analysis`.

## Procedure
1. Fix the goal and the snapshot date; list the features: recency (days since last order), frequency (order count), monetary (net spend).
2. Clean the base: remove test accounts, internal users and refunded-only customers; use net amounts excluding VAT.
3. Start with RFM quintiles (NTILE 5 per metric) and map score combinations to named segments.
4. For clustering, log-transform skewed monetary values, standardize features (z-score) and pin the random seed.
5. Choose k using the elbow curve and silhouette score; reject k whose smallest cluster is too small to act on.
6. Test stability by re-running with different seeds and a different sample; compare cluster assignment agreement.
7. Profile each segment: size, revenue share, average order value, margin, channel mix.
8. Attach one concrete action and one KPI per segment.

## Output
A segment table (definition rule, customer count, revenue share, profile metrics, recommended action), a segment scatter or bar chart, and a customer-to-segment export keyed by customer ID.

## Verify
- Every customer maps to exactly one segment and counts sum to the base.
- Segments stay similar across seeds and across two adjacent snapshot dates.
- Segment revenue shares sum to 100% and match the revenue source total.
