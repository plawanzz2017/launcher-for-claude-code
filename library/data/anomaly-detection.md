---
name: anomaly-detection
group: business-intelligence-analytics
description: "Detect and triage outliers in business KPI time series using seasonal decomposition and robust scoring. Pick it when a metric spikes or drops and you must separate data faults from real events."
keywords_th: ["ตรวจจับความผิดปกติ", "ค่าผิดปกติ", "ยอดขายพุ่งผิดปกติ", "ยอดตกผิดปกติ", "outlier", "แจ้งเตือน KPI"]
keywords_en: ["outlier detection", "spike drop", "MAD modified z-score", "STL residual", "isolation forest", "KPI alerting"]
related: ["trend-analysis", "statistical-analysis", "spc-analysis", "fraud-indicator-analysis"]
---
# anomaly-detection

## When to use
- Daily revenue, order count or refund rate shows a spike or drop and you must decide whether it is real or a pipeline fault.
- You are setting up a threshold or alert rule for a KPI series and need a defensible method.
- A metric must be audited for outliers before an executive review.

## When NOT to use
- Control charts on production measurements: use `spc-analysis`.
- Searching transactions for fraud patterns: use `fraud-indicator-analysis`.

## Procedure
1. Fix the KPI definition, grain (hour/day), timezone and source table; confirm with the metric owner.
2. Profile the series: missing dates, duplicate keys, late-arriving loads, null rate. Repair or flag before detecting.
3. Decompose with STL (weekly period 7, or 12 for monthly data) and score the residuals; keep a holiday and promotion calendar.
4. Score with robust statistics: modified z = 0.6745 * (x - median) / MAD, flag |z| > 3.5; cross-check with IQR fences (Q1 - 1.5*IQR, Q3 + 1.5*IQR). For many dimensions use Isolation Forest with contamination set explicitly.
5. Backtest on known incidents; report precision, recall and alerts per week.
6. Triage every flag as data fault, business event or true anomaly; slice by region, channel and product to localize the source.
7. Chart actual versus expected band with flagged points.

## Output
A flagged-anomaly table (date, actual, expected, score, dimension slice, classification, owner), the method and threshold settings, an actual-vs-band chart, and recommended actions.

## Verify
- Recompute three flagged points by hand with the stated formula and match the table.
- Confirm flags do not cluster on holidays or promotions already in the calendar.
- Check that the alert count per week is workable and the backtest recall on known incidents is reported.
