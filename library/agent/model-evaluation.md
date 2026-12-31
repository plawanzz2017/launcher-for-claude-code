---
name: model-evaluation
group: ai-governance-enterprise-security
description: "Evaluate an AI model or prompt change against a fixed test set with metrics, slices, confidence intervals, and a pass/fail gate. Use before adopting or releasing a model in a governed setting."
keywords_th: ["ประเมินโมเดล", "ชุดทดสอบ AI", "วัดความแม่นยำโมเดล", "เปรียบเทียบโมเดล", "เกณฑ์ผ่านก่อนใช้งานจริง", "ทดสอบอคติและความปลอดภัย"]
keywords_en: ["eval set", "benchmark harness", "regression gate", "confidence interval", "LLM-as-judge calibration", "slice analysis"]
related: ["llm-evaluation", "agent-evaluation", "benchmark-analysis", "bias-assessment"]
---
# model-evaluation

## When to use
- Comparing two candidate models or prompt versions for a governed internal use case before approval.
- Setting a release gate so a model upgrade cannot ship if quality or safety regresses.
- Producing evaluation evidence for an AI risk or governance review.

## When NOT to use
- Evaluating multi-step agent task completion and tool use: use `agent-evaluation`.
- Dedicated fairness analysis across groups: use `bias-assessment`.

## Procedure
1. Define the task, risk level, owner, and acceptance criteria in writing before running anything.
2. Build or confirm the test set: representative of production traffic, labeled with a documented guideline, split into dev and held-out sets, and checked for overlap with any training or prompt examples.
3. Pick metrics matched to the task: accuracy, precision, recall, and F1 for classification; exact match or rubric score for generation; refusal and unsafe-output rates for safety; latency and cost per request.
4. Pin the model version, prompt, temperature, and tool configuration. Run each setting at least 4 times when output is stochastic.
5. Report the mean, standard deviation, and n; add a bootstrap confidence interval. If the difference between candidates is smaller than the run-to-run spread, state that no ranking is supported.
6. Break results down by slice (language, document type, user group, difficulty) and list the worst slices.
7. If an LLM judge scores outputs, calibrate it on a human-labeled subset and report agreement such as Cohen's kappa.
8. Review failures by category and compare against the previous baseline and the gate thresholds.

## Output
An evaluation report: setup and versions, metric table with intervals, slice analysis, failure taxonomy, gate decision, and the reproducible run configuration.

## Verify
- Rerunning with the pinned configuration reproduces the metrics within the reported spread.
- No test items appear in the prompt examples or tuning data.
- The gate decision follows the pre-registered thresholds, not post-hoc ones.
