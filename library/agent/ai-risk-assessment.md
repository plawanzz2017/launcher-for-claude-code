---
name: ai-risk-assessment
group: ai-governance-enterprise-security
description: "Assess risks of an AI system: map threats, harms and obligations, rate likelihood and impact, assign controls and owners. Use before launching or materially changing an AI use case."
keywords_th: ["ประเมินความเสี่ยง AI", "ความเสี่ยงระบบ AI", "ธรรมาภิบาล AI", "มาตรการควบคุม", "ทะเบียนความเสี่ยง", "NIST AI RMF", "ผลกระทบจาก AI"]
keywords_en: ["AI risk register", "NIST AI RMF", "ISO/IEC 42001", "EU AI Act risk tier", "impact assessment", "control mapping", "residual risk"]
related: ["bias-assessment", "threat-modeling", "risk-register", "model-governance"]
---
# ai-risk-assessment

## When to use
- A team proposes a new LLM or ML feature and needs a risk assessment before approval.
- An existing AI system adds new data sources, users or autonomy and must be reassessed.
- An auditor asks for evidence that AI risks were identified, rated and owned.

## When NOT to use
- Writing the organisation's AI rules: use `ai-policy-design`.
- Lifecycle control of model versions and approvals: use `model-governance`.

## Procedure
1. Describe the system: purpose, users, data used, model or vendor, autonomy level, human oversight, and deployment context.
2. Classify the use against applicable regimes (for example EU AI Act tiers if EU users are affected, Thai PDPA for personal data); name what legal counsel must confirm.
3. Identify risks by NIST AI RMF functions (Govern, Map, Measure, Manage): harmful output, bias, privacy leakage, prompt injection, over-reliance, data poisoning, vendor lock-in.
4. Score each risk on a stated scale (likelihood x impact, 1-5 each) and record inherent score.
5. Assign controls (guardrails, access scoping, human approval, logging, red-team tests) and an accountable owner and due date.
6. Define test evidence per control: test set, pass criterion, last run date.
7. Recompute residual risk, record accepted risks with a named approver, and set a review trigger.

## Output
A risk register (ID, description, score, control, owner, evidence, residual score) plus a one-page assessment summary and an audit trail of decisions.

## Verify
- Every high inherent risk has at least one control with test evidence.
- Scores use one documented scale and residual is never above inherent.
- Each risk has a named owner, not a team alias.

## Limits
Not legal, compliance or audit advice. Regulatory classification and risk acceptance must be confirmed by legal counsel, the data protection officer and accountable executives.
