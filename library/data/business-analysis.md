---
name: business-analysis
group: business-intelligence-analytics
description: "Analyze business data against defined KPIs, compare periods or segments, and produce traceable findings with a decision recommendation. Pick it for 'why did this metric move' questions."
keywords_th: ["วิเคราะห์ธุรกิจ", "วิเคราะห์ยอดขาย", "ทำไมตัวเลขตก", "เปรียบเทียบช่วงเวลา", "สรุปข้อเสนอผู้บริหาร", "วิเคราะห์ข้อมูลเชิงธุรกิจ", "วิเคราะห์ตามกลุ่มลูกค้า"]
keywords_en: ["root cause of metric change", "period-over-period comparison", "segment breakdown", "driver analysis", "business insights", "decision recommendation", "YoY MoM analysis"]
related: ["kpi-design", "variance-analysis", "trend-analysis", "statistical-analysis"]
---
# business-analysis

## When to use
- Revenue or conversion dropped month over month and leadership wants the drivers and a recommended action.
- You must compare regions, products or customer segments and say which one deserves investment.
- A stakeholder hands you a dataset and a vague question; it must become a defined, answerable analysis.

## When NOT to use
- Designing the metric definitions themselves: use `kpi-design`.
- Formal hypothesis tests or confidence intervals: use `statistical-analysis`.

## Procedure
1. Restate the decision to be supported and the KPI definition (numerator, denominator, grain, time zone, inclusions). Ask for anything missing instead of assuming.
2. Profile the data: row counts, null rates, duplicate keys, date coverage; reconcile totals to a trusted source such as the finance report.
3. Fix comparison windows (same weekday mix, seasonality, YoY versus MoM) and note calendar effects.
4. Decompose the change: price x volume x mix, or segment contribution = segment delta / total delta. Check that contributions sum to the total.
5. Look for Simpson's paradox by re-cutting the headline by the main dimension.
6. Test robustness: remove outliers, change the window, and see whether the conclusion survives.
7. Rank findings by size of impact and confidence, and separate observation from hypothesis.
8. Write recommendations with expected impact, owner, and what data would confirm or refute them.

## Output
An analysis memo: KPI definitions, data sources and filters, key tables, decomposition, ranked findings, limitations, and recommended actions with open questions.

## Verify
- Segment contributions sum to the headline change.
- Totals reconcile to the source system within a stated tolerance.
- Each recommendation traces to a specific table or number in the memo.
