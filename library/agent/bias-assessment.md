---
name: bias-assessment
group: ai-governance-enterprise-security
description: "Assess an AI system for group-level bias using fairness metrics, subgroup tests and mitigation records. Pick it for hiring, credit, support or any decision touching people."
keywords_th: ["ประเมินอคติ AI", "ความเป็นธรรมของโมเดล", "การเลือกปฏิบัติ", "ทดสอบกลุ่มย่อย", "fairness", "อคติในข้อมูลฝึก", "ตรวจสอบความเสมอภาค"]
keywords_en: ["demographic parity", "equalized odds", "disparate impact ratio", "subgroup analysis", "protected attributes", "fairness metrics", "counterfactual testing"]
related: ["ai-risk-assessment", "model-evaluation", "model-governance", "dataset-curation"]
---
# bias-assessment

## When to use
- A model screens résumés, scores customers or routes support cases and needs a fairness review before approval.
- An LLM assistant shows different tone or quality across names, genders or languages.
- A regulator or customer asks for evidence of bias testing.

## When NOT to use
- Overall risk scoring of the whole AI system: use `ai-risk-assessment`.
- General accuracy benchmarking: use `model-evaluation`.

## Procedure
1. Confirm the legal and policy basis with counsel: which attributes are protected in the relevant jurisdictions (must be confirmed, do not assume), and whether collecting them for testing is permitted under the data-protection rules.
2. Define the decision, the affected groups and the harm type (denied opportunity, lower quality, stereotyping).
3. Audit the data: group representation, label quality, proxy features such as postcode or school.
4. Choose metrics matching the harm: selection-rate ratio (the four-fifths rule of 0.8 is a screening heuristic, not a legal verdict), demographic parity difference, equalized odds (TPR and FPR gaps), calibration by group.
5. Compute each metric per group with confidence intervals; flag groups with too few samples rather than reporting noisy gaps.
6. For generative systems run counterfactual prompt pairs that differ only in the group cue and score outputs with a blind rubric.
7. Record mitigations (reweighting, threshold change, prompt change, human review), re-measure, and note residual gaps and the accepted trade-offs.

## Output
Bias assessment report: scope, data audit, metric table with intervals, mitigation log, residual risk sign-off by the named owner.

## Verify
- Every reported gap has a group sample size and interval.
- Re-running the pinned test set reproduces the same metrics.
- Mitigation did not worsen another group's error rate.
