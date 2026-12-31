---
name: evidence-grading
group: research-knowledge-management
description: "Grade the strength of evidence behind research claims using GRADE-style criteria and study-design hierarchy. Pick it to rate certainty per claim, not to summarize literature."
keywords_th: ["ประเมินระดับหลักฐาน", "จัดระดับความน่าเชื่อถือ", "คุณภาพหลักฐาน", "ความเชื่อมั่นของหลักฐาน", "ลำดับชั้นหลักฐาน", "ประเมินความเสี่ยงอคติ"]
keywords_en: ["GRADE certainty", "risk of bias", "levels of evidence", "study design hierarchy", "RoB 2", "confidence rating", "strength of evidence"]
related: ["research-quality-review", "literature-review", "source-verification", "fact-checking"]
---
# evidence-grading

## When to use
- You have a set of studies supporting a claim and need a certainty rating (high/moderate/low/very low) for each outcome.
- A report mixes RCTs, cohort studies and expert opinion and the reader needs to know which claims are solid.
- A reviewer asks why a recommendation is stated as strong or weak.

## When NOT to use
- Writing the narrative review itself: use `literature-review` or `research-synthesis`.
- Checking a single quote or statistic against its origin: use `fact-checking` or `source-verification`.

## Procedure
1. Fix the question in PICO form (population, intervention/exposure, comparator, outcome) and list each outcome separately; grade per outcome, never per paper.
2. Record each source's design (RCT, cohort, case-control, cross-sectional, case series, expert opinion, grey literature) in a table with citation, year, sample size.
3. Assign a starting level: randomized evidence starts high, observational starts low.
4. Assess downgrade domains: risk of bias (RoB 2 for RCTs, ROBINS-I for non-randomized), inconsistency (heterogeneity, I-squared if pooled), indirectness, imprecision (wide confidence interval, small n), publication bias.
5. Assess upgrade domains for observational work: large effect, dose-response, plausible confounding that would reduce the effect.
6. Separate fact (reported result) from inference (author interpretation) and from your own assumption; label each.
7. Record the final certainty with a one-line rationale per domain changed, and mark anything you could not verify, such as a retraction status or the protocol registration, as 'to confirm'.

## Output
An evidence profile table (outcome, number of studies, design, each domain judgement, final certainty) plus a short list of claims by certainty tier and a limitations paragraph, with full citations.

## Verify
- Every certainty rating has at least one stated domain reason; none is a bare label.
- No outcome is rated from a single study's abstract only; full text or methods were checked.
- Claims in the summary match the tier in the table, with no upgrade by wording alone.
