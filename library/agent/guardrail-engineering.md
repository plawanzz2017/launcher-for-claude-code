---
name: guardrail-engineering
group: ai-ml-agent-engineering
description: "Engineer layered guardrails for LLM apps and agents: input and output filters, tool allowlists, schema validation, fail-closed rules and red-team test suites. Use before exposing an AI feature to users."
keywords_th: ["การ์ดเรลสำหรับ AI", "ป้องกันคำตอบอันตราย", "กรองอินพุตเอาต์พุต", "จำกัดสิทธิ์เครื่องมือเอเจนต์", "ทดสอบ red team", "นโยบายความปลอดภัยโมเดล"]
keywords_en: ["LLM guardrails", "content filter", "output validation", "tool allowlist", "red teaming", "fail closed", "refusal rate"]
related: ["prompt-injection-defense", "pii-redaction", "human-approval-gate", "agent-permission-management"]
---
# guardrail-engineering

## When to use
- Launching a chatbot or agent that takes untrusted user input or calls tools with side effects.
- Adding output checks (schema, policy, PII) between a model and a downstream system.
- Measuring whether existing guardrails block harmful cases without blocking legitimate ones.

## When NOT to use
- Defending specifically against injected instructions in retrieved content: use `prompt-injection-defense`.
- Reviewing application code for vulnerabilities: use `security-code-review`.

## Procedure
1. Write the risk list for this system: harmful content, data leakage, unauthorized tool actions, off-topic use, cost abuse. Rank by impact and likelihood.
2. Map each risk to a control layer: input check, system prompt rule, tool permission, output check, post-action audit. Never rely on the prompt alone for anything with real-world impact.
3. Enforce least privilege on tools: explicit allowlist, argument validation against a JSON schema, read-only by default, rate and spend limits.
4. Validate outputs: parse against schema, run policy and PII checks, and define a fail-closed response (safe refusal or human escalation) when a check errors or times out.
5. Build an evaluation set of at least 200 cases: attack prompts, benign near-misses, and multi-turn escalations, labeled with the expected action.
6. Measure block rate on attacks, false-positive rate on benign cases and added latency per layer; tune thresholds on a dev split and report on a held-out split.
7. Log every guardrail decision with request id and rule triggered; route blocked and borderline cases to review.
8. Re-run the suite on every model, prompt or policy change.

## Output
A guardrail spec and test report: risk table, layer-by-control matrix, tool permission list, evaluation set, metrics per layer, and fail-closed behaviors.

## Verify
- A forced timeout or exception in a guardrail results in refusal, not pass-through.
- Held-out attack cases are blocked at a rate reported with the benign false-positive rate beside it.
- A tool call with out-of-schema arguments is rejected before execution.
