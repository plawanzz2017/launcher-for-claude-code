---
name: trend-analysis
group: business-intelligence-analytics
description: "Measure direction, seasonality and change points of a KPI over time, and separate real trend from noise. Use for MoM/YoY questions, growth rates and trend charts."
keywords_th: ["วิเคราะห์แนวโน้ม", "เทรนด์ยอดขาย", "ฤดูกาล", "เติบโตเทียบปีก่อน", "อัตราการเติบโต", "แนวโน้มรายเดือน"]
keywords_en: ["time series trend", "seasonality decomposition", "YoY MoM growth", "CAGR", "moving average", "change point"]
related: ["trend-monitoring", "forecasting-model", "anomaly-detection", "statistical-analysis"]
---
# trend-analysis

## When to use
- A stakeholder asks whether monthly orders are really rising or just seasonal.
- You need YoY, MoM and CAGR growth figures with a trend chart for a KPI review.
- A KPI jumped or dropped and you must tell a level shift from a one-off spike.

## When NOT to use
- Future values or confidence bands are the goal: use `forecasting-model`.
- Continuous alerting on live metrics is needed: use `trend-monitoring`.

## Procedure
1. Confirm the KPI definition, grain (day/week/month), time zone and source table; record any definition change dates.
2. Drop or flag the incomplete latest period; never compare a partial month with a full one.
3. Normalize calendar effects: working days, holidays (e.g. Songkran), 4-4-5 vs calendar weeks.
4. Decompose into trend, seasonal and residual (classical or STL, period 12 for monthly, 7 for daily).
5. Estimate direction with a regression slope and its confidence interval, plus a Mann-Kendall test when data is non-normal; CAGR = (end/start)^(1/years) - 1.
6. Compare YoY on the same calendar basis; check the base effect when the prior year was abnormal.
7. Mark change points and outliers, and annotate known events such as promotions or outages.
8. Chart the actual series with the trend line and state the decision recommendation.

## Output
A trend report: KPI definition, data source and period, decomposition chart, growth table (MoM, YoY, CAGR), significance statement, annotated events and a recommendation.

## Verify
- Recomputed YoY and CAGR from raw totals match the report to the rounding precision.
- Seasonal components sum to roughly zero over a full cycle and the residual shows no remaining pattern.
- The trend conclusion does not flip when the start or end period is shifted by one.
