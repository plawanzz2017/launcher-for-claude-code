---
name: benchmark-analysis
group: business-intelligence-analytics
description: "Compare a company's KPIs against peers, industry medians or its own history using normalized metrics and percentile gaps. Pick it to find where performance lags or leads."
keywords_th: ["เปรียบเทียบกับคู่แข่ง", "เทียบมาตรฐานอุตสาหกรรม", "benchmark", "ช่องว่างผลงาน", "เทียบกับค่าเฉลี่ยอุตสาหกรรม", "เปรียบเทียบสาขา"]
keywords_en: ["peer comparison", "industry benchmark", "percentile rank", "gap analysis", "best in class", "internal benchmarking"]
related: ["competitor-analysis", "competitive-intelligence", "variance-analysis", "kpi-design"]
---
# benchmark-analysis

## When to use
- Management asks whether a margin, churn or delivery-time figure is good relative to peers or industry.
- Branches, plants or teams inside one company must be ranked fairly on the same KPI.
- A target must be justified with an external or historical reference point.

## When NOT to use
- Qualitative market positioning and strategy: use `competitor-analysis`.
- Explaining a budget-vs-actual difference: use `variance-analysis`.

## Procedure
1. Define the KPI precisely and the comparison set; record the source and date of every benchmark and confirm its licence or public availability.
2. Check comparability: same formula, accounting basis, period, currency, and size band. Document each mismatch.
3. Normalize: use ratios (per employee, per revenue unit, per square metre) and, for multi-year data, index to a base year or adjust for inflation.
4. Compute position: percentile rank, gap to median, gap to top quartile (gap % = (own - benchmark) / benchmark).
5. Handle small peer sets: report median and interquartile range instead of mean, and state n.
6. Segment the gap by product, region or customer type to locate where it originates.
7. Rank improvement opportunities by gap size times business weight, and visualize with a bar-vs-median or quartile chart.

## Output
A benchmark table (own value, peer median, quartiles, gap, percentile, n, source), a gap chart, a comparability-caveat list, and prioritized opportunities.

## Verify
- Every benchmark value has a source, date and a confirmed matching definition.
- Percentile and gap figures recompute from the raw peer list.
- Conclusions are not driven by one outlier peer; rerun with the median to confirm.
