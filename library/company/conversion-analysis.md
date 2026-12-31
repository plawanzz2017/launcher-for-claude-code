---
name: conversion-analysis
group: sales-marketing-crm
description: "Analyzes funnel conversion: step rates, drop-off, segment splits and A/B significance with explicit denominators. Pick it to find where and why leads or visitors fail to convert."
keywords_th: ["วิเคราะห์คอนเวอร์ชัน", "อัตราการแปลง", "ฟันเนล", "จุดหลุดของลูกค้า", "ทดสอบ A/B", "อัตราปิดการขาย", "วิเคราะห์ funnel"]
keywords_en: ["funnel analysis", "drop-off rate", "conversion rate", "A/B test significance", "lead to opportunity", "sample ratio mismatch", "attribution window", "step conversion"]
related: ["conversion-optimization", "cohort-analysis", "web-analytics", "churn-analysis"]
---
# conversion-analysis

## When to use
- Conversion from visit to signup or lead to closed-won dropped and the team needs to locate the weak step.
- An A/B test finished and someone must judge whether the lift is real.
- Channels or segments report different conversion and need a like-for-like comparison.

## When NOT to use
- Designing changes to raise conversion belongs to `conversion-optimization`.
- Retention over time by signup group belongs to `cohort-analysis`.

## Procedure
1. Define each funnel step and its event or CRM stage, the unit counted (sessions, users, leads) and the time window. Write the denominator beside every rate.
2. Check data quality: duplicate events, bot traffic, missing UTM, stage skips in the CRM.
3. Compute step rate = step n / step n-1 and overall rate = final / first, with a Wilson confidence interval for each.
4. Split by channel, device, segment and cohort date; compare the aggregate with the splits to catch Simpson's paradox.
5. For experiments, run a sample ratio mismatch chi-square on assignment counts first, then a two-proportion z-test; report absolute and relative lift with interval and the planned sample size.
6. Align the attribution window and lag so late conversions do not look like drop-off.
7. Rank drop-off causes as hypotheses, marking which are data-backed versus assumed.

## Output
A report with a funnel table (counts, rates, intervals), segment breakdown, test results where relevant, findings ranked by impact, and a definitions and caveats section.

## Verify
- Step counts are monotonic and sum back to the source totals.
- Intervals are shown and no conclusion is drawn from a difference inside the interval.
- Re-running the query for one segment by hand reproduces the table value.
