---
name: model-governance
group: ai-governance-enterprise-security
description: "Set up lifecycle governance for ML and LLM models: inventory, versioning, validation gates, monitoring, change approval and retirement. Use when models need accountable, auditable control."
keywords_th: ["การกำกับดูแลโมเดล", "ทะเบียนโมเดล", "model card", "ตรวจสอบโมเดลก่อนใช้งาน", "ติดตามโมเดลดริฟต์", "อนุมัติเปลี่ยนโมเดล", "วงจรชีวิตโมเดล"]
keywords_en: ["model inventory", "model card", "validation gate", "drift monitoring", "PSI", "model change approval", "model retirement"]
related: ["model-evaluation", "ai-system-documentation", "llm-evaluation", "ai-risk-assessment"]
---
# model-governance

## When to use
- An organisation runs several models with no central inventory or named owners.
- A model update (new base model, retrained weights, changed prompt) needs a defined approval and rollback path.
- A regulator or auditor requests documentation of how a production model was validated and monitored.

## When NOT to use
- Measuring accuracy of a single model: use `model-evaluation` or `llm-evaluation`.
- Writing the organisation-wide rules: use `ai-policy-design`.

## Procedure
1. Build the inventory: model ID, purpose, owner, version, training or vendor source, data lineage, risk tier, deployment location.
2. Write a model card per entry: intended use, out-of-scope use, metrics by subgroup, known limitations, evaluation data description.
3. Define validation gates per tier: performance threshold, fairness check, robustness and prompt-injection tests, privacy review, security review.
4. Require a change record for every update: what changed, test results vs previous version, approver, rollback plan, date.
5. Set monitoring: input drift (population stability index, PSI; common alert thresholds should be set by the team, not assumed), output quality sampling, error and incident rates, cost.
6. Define retirement and re-validation triggers (time-based review, drift breach, data source change, vendor deprecation).
7. Keep an audit trail: immutable log of approvals and version-to-deployment mapping.

## Output
A model inventory table, model card template filled for each model, a gate checklist per risk tier, and a change and monitoring procedure.

## Verify
- Every production endpoint maps to exactly one inventory entry and version.
- Each approval has a named approver who is not the model author.
- Rollback to the previous version was actually tested.

## Limits
Not legal or audit advice. Risk tiering and regulatory obligations must be confirmed by compliance, legal and the accountable business owner.
