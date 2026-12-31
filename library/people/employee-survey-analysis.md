---
name: employee-survey-analysis
group: hr-legal-administration
description: "Analyses engagement and pulse survey data: response rate, favorability, eNPS, reliability, driver analysis and comment themes with anonymity rules. Pick it for HR survey reports."
keywords_th: ["วิเคราะห์แบบสำรวจพนักงาน", "ความผูกพันพนักงาน", "แบบสอบถามความพึงพอใจ", "คะแนน eNPS", "สรุปความคิดเห็นพนักงาน", "pulse survey", "รายงานผลสำรวจ"]
keywords_en: ["engagement survey", "eNPS", "favorability score", "Likert analysis", "pulse survey", "driver analysis", "comment coding"]
related: ["survey-analysis", "statistical-analysis", "customer-feedback-analysis", "data-visualization"]
---
# employee-survey-analysis

## When to use
- Reporting annual engagement survey results by department and tenure.
- Calculating eNPS and finding key drivers of low engagement.
- Coding open-text comments into themes without exposing individuals.

## When NOT to use
- Customer or market surveys: use `survey-analysis`.
- Generic hypothesis testing: use `statistical-analysis`.

## Procedure
1. Confirm survey design, consent and data-use terms, and the minimum reporting group size (commonly 5–10; confirm company policy).
2. Clean data: remove duplicates and straight-liners, check reverse-coded items, document missing values.
3. Compute response rate = responses ÷ invited, per group, and flag low-coverage groups.
4. Score items: mean, favorability (top-2-box %), and eNPS = %promoters (9–10) − %detractors (0–6) when a 0–10 item exists.
5. Check scale reliability with Cronbach's alpha per dimension and drop or flag weak items.
6. Compare groups and prior waves with effect sizes and confidence intervals, not raw differences; suppress cells below the minimum size, including by subtraction across overlapping cuts.
7. Run driver analysis (correlation or regression of dimensions on overall engagement) and state it is associative.
8. Code comments into themes, with quotes stripped of identifying details.

## Output
A results tables pack (response, favorability, eNPS, drivers), a themes summary, and a list of suppressed cells, with recommendations framed as hypotheses.

## Verify
- No reported group is below the minimum size, including derived cuts.
- Recomputed favorability and eNPS match the dashboard.
- Differences cited are supported by interval or effect size.

## Limits
This is not professional HR or legal advice. Individual-level follow-up, discipline or re-identification of respondents must not occur; data protection law and a qualified HR professional's review apply.
