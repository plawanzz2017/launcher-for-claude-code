---
name: statistical-analysis
group: business-intelligence-analytics
description: "Select and run statistical tests, confidence intervals, effect sizes and power checks on business data, validating assumptions. Pick it to decide if a difference or relationship is real."
keywords_th: ["วิเคราะห์สถิติ", "ทดสอบสมมติฐาน", "ค่า p-value", "ช่วงความเชื่อมั่น", "A/B test", "ถดถอยเชิงเส้น", "ขนาดตัวอย่าง", "เปรียบเทียบสองกลุ่ม"]
keywords_en: ["hypothesis test", "t-test vs Mann-Whitney", "confidence interval", "effect size", "multiple comparisons correction", "power analysis", "regression diagnostics", "bootstrap"]
related: ["biostatistics", "sensitivity-analysis", "anomaly-detection", "forecasting-model"]
---
# statistical-analysis

## When to use
- An A/B test shows a conversion lift and you must say whether it is statistically and practically meaningful.
- You need to compare means or proportions across groups, or test association between two variables.
- A stakeholder asks for a sample size or the minimum detectable effect before running an experiment.

## When NOT to use
- Descriptive KPI breakdowns without inference: use `business-analysis`.
- Clinical or epidemiological study designs: use `biostatistics`.

## Procedure
1. Define the question, unit of observation, outcome type (continuous, binary, count, time-to-event) and the primary hypothesis before looking at results.
2. Check data: independence of observations, duplicates, missingness mechanism, outliers; note clustering such as repeated customers.
3. Choose the test from outcome and design: two-sample t-test (Welch) or Mann-Whitney for continuous; two-proportion z-test or Fisher's exact for binary; chi-square for tables; ANOVA or Kruskal-Wallis for several groups; regression for adjusted effects.
4. Verify assumptions: normality of residuals (Q-Q plot), variance equality, expected cell counts of at least 5 for chi-square; use bootstrap if they fail.
5. Report effect size (Cohen's d, risk difference, odds ratio) with a 95% confidence interval, not only the p-value.
6. Correct for multiple comparisons (Bonferroni, Holm, or Benjamini-Hochberg) and do not peek at sequential results without a stopping rule.
7. Run a power or sample-size calculation: n depends on alpha, power, variance and minimum detectable effect.
8. State limitations and whether the effect is practically relevant in business terms.

## Output
An analysis report: hypotheses, test choice with justification, assumption checks, estimate with CI, p-value (adjusted if needed), power statement, and a plain-language conclusion, plus the reproducible script.

## Verify
- Re-running with a fixed random seed reproduces every number.
- A second method (e.g. bootstrap or non-parametric test) gives a consistent conclusion.
- Degrees of freedom and group sizes in the output match the raw row counts.
