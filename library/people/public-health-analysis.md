---
name: public-health-analysis
group: healthcare-life-sciences
description: "Analyzes population health data: surveillance indicators, rates with proper denominators, age standardization, trends and disparities. Pick it for community or regional health reporting."
keywords_th: ["วิเคราะห์สาธารณสุข", "อัตราต่อประชากรแสนคน", "ข้อมูลเฝ้าระวังโรค", "ปรับมาตรฐานอายุ", "แนวโน้มโรค", "ความเหลื่อมล้ำด้านสุขภาพ", "รายงานสถานการณ์โรค"]
keywords_en: ["surveillance data", "rate per 100,000", "age-standardized rate", "health disparities", "trend analysis", "denominator", "small number suppression", "reporting delay"]
related: ["epidemiology-analysis", "statistical-analysis", "health-data-visualization", "trend-analysis"]
---
# public-health-analysis

## When to use
- A provincial office needs monthly case counts converted to rates and compared across districts.
- An analyst must compare two regions with different age structures.
- A report needs a trend in a surveillance indicator with caveats on reporting delay.

## When NOT to use
- Study design, risk ratios or outbreak investigation: use `epidemiology-analysis`.
- Building the charts only: use `health-data-visualization`.

## Procedure
1. State the indicator definition (case definition, numerator, denominator, period, geography) and its source system; confirm the denominator year and source (for example census or registration estimates).
2. Check data quality: duplicates, missing age or district, changes in case definition, and reporting lag; flag the most recent weeks as incomplete.
3. Compute crude rate = cases / population x 100,000; add an exact or Poisson-based confidence interval for small counts.
4. For region comparisons, use direct age standardization: sum(age-specific rate x standard population weight); name the standard population used.
5. Test trends with a stated method (for example Poisson regression or joinpoint), and report effect with interval, not only p-values.
6. Apply small-cell suppression per the data owner's policy (threshold to be confirmed) before sharing tables.
7. Check for ecological fallacy when interpreting area-level results and list possible reporting artifacts.

## Output
Indicator table (numerator, denominator, rate, 95% CI), standardized comparison, trend summary, data-quality notes and suppression log.

## Verify
- Recomputing three rates by hand matches the table.
- Denominators and standard population are named and consistent across groups.
- Partial recent periods are labeled, not shown as declines.

## Limits
This is analytical support and not medical or policy advice. Public health decisions and publication of identifiable-risk tables need review by an epidemiologist or the responsible health authority.
