---
name: survey-analysis
group: research-knowledge-management
description: "Analyze survey response data: clean, weight, test and report results with margins of error. Pick it for questionnaire datasets (Likert, categorical), not for interview transcripts."
keywords_th: ["วิเคราะห์แบบสอบถาม", "วิเคราะห์ผลสำรวจ", "ข้อมูลแบบสอบถาม", "สถิติแบบสำรวจ", "ค่าความเชื่อมั่นแบบสอบถาม", "ไคสแควร์", "ลิเคิร์ท"]
keywords_en: ["Likert analysis", "Cronbach alpha", "response rate", "margin of error", "crosstab chi-square", "survey weighting", "nonresponse bias"]
related: ["statistical-analysis", "employee-survey-analysis", "customer-feedback-analysis", "interview-synthesis"]
---
# survey-analysis

## When to use
- You have exported questionnaire responses (CSV/XLSX) and need descriptive and comparative results by group.
- A Likert-scale instrument needs a reliability check before scores are combined.
- A stakeholder asks whether a difference between segments is real or just sampling noise.

## When NOT to use
- Coding open interviews into themes: use `interview-synthesis`.
- Employee engagement surveys with HR-specific reporting: use `employee-survey-analysis`.

## Procedure
1. Confirm the sampling frame, mode, field dates and codebook; compute response rate (completes / eligible invited) and note the definition used.
2. Clean: remove duplicates, speeders (very short completion time), straight-liners and out-of-range codes; log counts removed per rule.
3. Handle missing data explicitly (listwise vs pairwise); report missingness per item.
4. Reverse-code negatively worded items, then compute Cronbach's alpha per scale; flag alpha below roughly 0.7 as weak.
5. If weights are provided, apply them and use design-aware standard errors; for a simple random sample, margin of error is z * sqrt(p(1-p)/n).
6. Choose tests by measurement level: chi-square for categorical crosstabs (check expected counts of at least 5), Mann-Whitney or Kruskal-Wallis for ordinal data, t-test/ANOVA only for justified interval scales; report effect size, not only p.
7. Apply multiple-comparison correction (Bonferroni or Benjamini-Hochberg) when testing many items.
8. Report limitations: coverage, nonresponse bias, self-selection.

## Output
A cleaned dataset with a cleaning log, a results workbook or report with tables (n, percentage, CI, test, effect size) and a limitations section.

## Verify
- Base n in every table matches the cleaned dataset and percentages sum to about 100% where single-choice.
- Reverse-coded items were flipped before the scale score and alpha.
- Each significance claim states the test, assumption check and correction used.
