---
name: cohort-analysis
group: business-intelligence-analytics
description: "Group customers by first-event period and track retention, repeat purchase or revenue by age. Use for retention matrices and comparing acquisition cohorts."
keywords_th: ["วิเคราะห์ cohort", "อัตราการรีเทนชัน", "กลุ่มลูกค้าตามเดือนที่สมัคร", "ลูกค้ากลับมาซื้อซ้ำ", "ตาราง retention", "อายุลูกค้า"]
keywords_en: ["retention matrix", "cohort triangle", "repeat purchase rate", "net revenue retention", "customer lifecycle", "survival curve"]
related: ["churn-analysis", "customer-lifetime-value", "customer-segmentation", "conversion-analysis"]
---
# cohort-analysis

## When to use
- You must show whether customers acquired in recent months retain better than older ones.
- Marketing wants repeat-purchase rate by acquisition month or channel.
- Finance asks for revenue retention by signup cohort to support an LTV estimate.

## When NOT to use
- You need a per-customer churn probability: use `churn-analysis`.
- The goal is grouping customers by behavior, not time: use `customer-segmentation`.

## Procedure
1. Define the cohort event (signup, first paid order) and the activity event; confirm both with the data owner.
2. Build one row per customer with cohort_period = date_trunc(month, first_event_date); deduplicate IDs across systems.
3. Compute age index = months between activity period and cohort period; age 0 is the cohort month.
4. Aggregate active customers per cohort and age; retention(n) = active at age n / cohort size at age 0.
5. For revenue, report gross revenue retention (excludes expansion, capped at 100%) and net revenue retention separately.
6. Mask incomplete cells so the triangle never shows ages not yet reached; flag cohorts under a minimum size (for example n < 30).
7. Compare cohorts at the same age, and check whether mix of channel or product explains differences.
8. Plot a heatmap and retention curves, then write the decision proposal.

## Output
A retention matrix (cohort by age) with cohort sizes, a heatmap, curves for key cohorts, and a short findings list with the definitions used.

## Verify
- Age 0 retention equals 100% for every cohort.
- Cohort sizes sum to the distinct customer count in the source.
- No cell is computed for a period after the data cut-off date.
