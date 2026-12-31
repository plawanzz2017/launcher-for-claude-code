---
name: lead-scoring
group: sales-marketing-crm
description: "Design and validate lead scoring models (fit plus behavior) with thresholds, decay, and MQL/SQL handoff rules. Pick it to rank leads or recalibrate a score using conversion history."
keywords_th: ["ให้คะแนนลูกค้าเป้าหมาย", "ลีดสกอร์", "จัดลำดับลีด", "เกณฑ์ MQL", "ส่งต่อลีดให้เซลส์", "คุณภาพลีด", "โมเดลให้คะแนน"]
keywords_en: ["lead scoring model", "MQL SQL threshold", "fit and engagement score", "score decay", "lead qualification", "predictive scoring", "sales handoff"]
related: ["sales-pipeline", "customer-segmentation", "crm-data-quality", "churn-analysis"]
---
# lead-scoring

## When to use
- Building a first scoring model for inbound leads from CRM and marketing automation data.
- Recalibrating thresholds because sales rejects too many MQLs.
- Adding negative scores and time decay for stale or non-fit contacts.

## When NOT to use
- Managing stages, forecasts, and deal hygiene: use `sales-pipeline`.
- Cleaning duplicate or incomplete CRM records first: use `crm-data-quality`.

## Procedure
1. Collect inputs: closed-won and closed-lost leads with created dates, firmographic or demographic fields, activity logs, current score, and sales feedback. Record the date range.
2. Profile data quality: field fill rates, duplicates, and leakage fields recorded after conversion (exclude these from the model).
3. Split the score into fit (company size, industry, role, region) and engagement (visits, key page views, downloads, replies).
4. Derive weights from history: compare conversion rate per attribute value against the base rate, e.g. lift = segment conversion / overall conversion. Start with a rules-based model; use logistic regression only if there are enough conversions, and confirm what counts as enough.
5. Add negative points (competitor email, student address, unsubscribe) and decay, e.g. engagement points halve after 30 days; document the rule.
6. Set MQL and SQL thresholds from a score-band table: leads, conversion rate, and sales acceptance per band.
7. Backtest on a holdout period not used for weighting; report precision and recall at the threshold.
8. Write handoff rules: SLA for first contact, rejection reason codes, and a monthly recalibration review.

## Output
A scoring spec (attributes, points, decay, thresholds), a band performance table, backtest results, and handoff and SLA rules.

## Verify
- No input feature is only known after the lead converted or was contacted.
- Backtest uses a time-separated holdout and reports precision and recall, not just accuracy.
- Thresholds are supported by band-level conversion counts, and sales has reviewed the rejection codes.
