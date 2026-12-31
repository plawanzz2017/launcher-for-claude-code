---
name: epidemiology-analysis
group: healthcare-life-sciences
description: "Designs and analyzes epidemiologic studies: 2x2 tables, incidence, relative risk, odds ratios, confounding adjustment and outbreak description. Pick it for association and risk questions in health data."
keywords_th: ["ระบาดวิทยา", "อัตราอุบัติการณ์", "ค่า odds ratio", "ความเสี่ยงสัมพัทธ์", "สอบสวนการระบาด", "ตัวแปรกวน", "ตาราง 2x2"]
keywords_en: ["incidence prevalence", "relative risk", "odds ratio", "confounding", "Mantel-Haenszel", "outbreak investigation", "STROBE", "case-control cohort"]
related: ["public-health-analysis", "biostatistics", "statistical-analysis", "cohort-analysis"]
---
# epidemiology-analysis

## When to use
- A food-borne outbreak line list needs an attack-rate table and an exposure comparison.
- A researcher asks whether an exposure is associated with an outcome in cohort or case-control data.
- A reviewer wants an existing analysis checked for confounding and appropriate measures.

## When NOT to use
- Routine rate reporting and age standardization for surveillance: use `public-health-analysis`.
- Model fitting and hypothesis-test choice beyond epidemiology: use `biostatistics`.

## Procedure
1. Identify the design (cohort, case-control, cross-sectional, outbreak) because it fixes the valid measure: risk or rate ratio for cohorts, odds ratio for case-control.
2. Write the case definition and time, place and person description; plot an epidemic curve for outbreaks.
3. Build the 2x2 table (a, b, c, d); compute RR = [a/(a+b)] / [c/(c+d)] and OR = ad/bc, each with a 95% CI (for example log method); use Fisher's exact test when any expected cell is below 5.
4. List candidate confounders from subject knowledge, not only from data; stratify with Mantel-Haenszel or use logistic or Poisson regression and compare crude with adjusted estimates.
5. Assess bias: selection, recall, information, and immortal-time bias where follow-up is involved; check missing data pattern.
6. Report effect size, interval and sample size; avoid causal wording unless design and criteria support it.
7. Follow STROBE for reporting.

## Output
Study-design statement, 2x2 and stratified tables, crude and adjusted estimates with 95% CI, bias assessment and a STROBE checklist status.

## Verify
- OR and RR recomputed from the raw counts match the report.
- Row and column totals reconcile with the line list size.
- Adjusted and crude estimates are both shown and any large shift is explained.

## Limits
This is analytical support and not medical advice. Study conclusions, ethics approval and public health action require a qualified epidemiologist or biostatistician.
