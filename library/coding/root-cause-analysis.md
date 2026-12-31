---
name: root-cause-analysis
group: business-intelligence-analytics
description: "Find why a KPI moved by decomposing the change across dimensions and testing causes against evidence. Use when a metric dropped or spiked and the driver is unknown."
keywords_th: ["วิเคราะห์สาเหตุ", "หาสาเหตุหลัก", "ทำไมยอดตก", "5 Whys", "ก้างปลา", "แยกองค์ประกอบการเปลี่ยนแปลง"]
keywords_en: ["root cause", "KPI drop", "driver analysis", "price volume mix", "Pareto", "Ishikawa fishbone"]
related: ["variance-analysis", "anomaly-detection", "defect-analysis", "trend-analysis"]
defers_to: ["diagnose"]
---
# root-cause-analysis

## When to use
- Weekly revenue fell 12% and nobody knows which region, product or channel caused it.
- Conversion or return rate spiked and you must separate a real driver from a data issue.
- A margin variance needs to be split into price, volume, mix and cost effects.

## When NOT to use
- A software defect or failing program is the problem: use `diagnose`.
- You only need budget-versus-actual variance numbers: use `variance-analysis`.

## Procedure
1. State the anomaly precisely: KPI, definition, baseline period, size of delta and first date it appeared.
2. Rule out data causes first: late-arriving data, pipeline or schema changes, duplicate loads, timezone shifts, changed KPI definition.
3. Decompose the delta by each dimension: contribution = segment delta / total delta; for revenue use price-volume-mix.
4. Rank contributors with a Pareto view and drill down only into the top segments.
5. Check for Simpson's paradox by comparing aggregate and segment-level direction.
6. Build a timeline of events (releases, promotions, price changes, outages) and align it with the break date.
7. List hypotheses (fishbone or 5 Whys), then test each with a counterfactual or comparison group.
8. Separate confirmed cause, probable cause and unverified hypotheses.

## Output
A findings document: anomaly statement, contribution table by dimension, event timeline, hypothesis table with evidence status, confirmed root cause and recommended actions with owners.

## Verify
- Segment contributions sum exactly to the total delta.
- The cause explains the timing, not only the size, of the change.
- The same drop does not appear in a control segment the cause should not touch.
