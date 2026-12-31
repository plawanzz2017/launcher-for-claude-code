---
name: executive-reporting
group: business-intelligence-analytics
description: "Build a concise executive KPI report: headline metrics, variance versus target and prior period, drivers and decisions needed. Pick it for monthly or quarterly management packs."
keywords_th: ["รายงานผู้บริหาร", "สรุปผลงานรายเดือน", "รายงาน KPI", "รายงานไตรมาส", "สรุปสำหรับ CEO", "management report"]
keywords_en: ["management pack", "board report", "monthly business review", "KPI summary", "variance commentary", "one-page report"]
related: ["executive-briefing", "report-writer", "data-storytelling", "performance-scorecard"]
---
# executive-reporting

## When to use
- A monthly or quarterly management pack must go to the leadership team with KPIs against target.
- A board or steering meeting needs one page showing what changed, why, and what is asked of them.
- Several departments' metrics must be consolidated under one set of definitions.

## When NOT to use
- Slides with speaker notes for a talk: use `executive-presentation`.
- A live monitoring view with filters: use `dashboard-builder`.

## Procedure
1. Confirm audience, decision to be made, period, and the KPI dictionary (formula, source, owner, currency, calendar vs fiscal period).
2. Pull data and reconcile totals to the system of record (for example finance ledger) before analysis; note any gap.
3. Compute actual vs target, vs prior period and vs prior year: variance = actual - comparator, variance % = variance / |comparator|; guard against zero denominators.
4. Decompose the largest variances into drivers (volume, price, mix, one-off) so the commentary is causal, not descriptive.
5. Select 5-8 headline KPIs; rank by materiality, not by ease of chart.
6. Write each insight as claim, evidence number, implication, and action with owner and date.
7. Chart with consistent axes, labelled units, and no truncated bars.
8. Add a definitions and data-caveat footer.

## Output
A one-to-two page report: headline KPI table with RAG status, three to five driver insights, decisions or risks, and an appendix of definitions and data sources.

## Verify
- Every headline figure ties to the reconciled source within stated rounding.
- Variance signs and percentages recompute correctly, including favourable/unfavourable direction for cost metrics.
- Each recommendation names an owner and is supported by a number shown in the report.
