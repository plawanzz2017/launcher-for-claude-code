---
name: biostatistics
group: healthcare-life-sciences
description: "Plan and review biostatistical analyses for clinical and life-science data: sample size, test choice, survival, missing data. Use when a study needs a defensible, traceable stats method."
keywords_th: ["ชีวสถิติ", "ขนาดตัวอย่าง", "กำลังการทดสอบ", "ค่า p-value", "ช่วงความเชื่อมั่น", "วิเคราะห์การรอดชีวิต", "แผนวิเคราะห์สถิติ"]
keywords_en: ["sample size", "power calculation", "Kaplan-Meier", "Cox regression", "statistical analysis plan", "multiplicity adjustment", "missing data imputation"]
related: ["statistical-analysis", "epidemiology-analysis", "public-health-analysis", "evidence-grading"]
---
# biostatistics

## When to use
- A researcher needs a sample size or power calculation for a two-arm trial or cohort study.
- You must choose and justify a test or model (t-test vs Mann-Whitney, logistic vs Cox) for a given endpoint.
- A draft statistical analysis plan (SAP) or results section needs review for multiplicity and missing-data handling.

## When NOT to use
- General business or non-clinical statistics: use `statistical-analysis`.
- Population-level disease burden or outbreak work: use `epidemiology-analysis`.

## Procedure
1. State the question, estimand, primary endpoint type (binary, continuous, time-to-event) and unit of analysis.
2. Confirm the design (parallel, crossover, cluster, observational) and the reporting guideline that applies (CONSORT, STROBE); check ICH E9 if the study is regulated.
3. Compute sample size from alpha, power, effect size and variance; for events-driven designs, derive required events, then inflate for dropout.
4. Select the model, check its assumptions (normality of residuals, proportional hazards via Schoenfeld residuals, independence) and name the fallback.
5. Pre-specify multiplicity control (Bonferroni, Holm, hierarchical testing) for secondary endpoints and subgroups.
6. Define missing-data handling (complete case only as sensitivity; multiple imputation or MMRM as primary where justified).
7. Report effect sizes with 95% confidence intervals, not p-values alone, and keep the script and seed for reproducibility.

## Output
A SAP-style document: endpoint table, sample-size calculation with inputs, chosen models with assumption checks, multiplicity and missing-data rules, and a reproducible analysis script outline.

## Verify
- Recompute the sample size with a second method or tool and compare.
- Confirm the effect size and variance inputs cite a source, not a guess.
- Check that every reported test maps to a pre-specified endpoint and the denominators match the analysis set.

## Limits
This output is educational and methodological, not professional advice. Protocols, SAPs and regulatory submissions must be reviewed and signed off by a qualified biostatistician and the study's ethics committee.
