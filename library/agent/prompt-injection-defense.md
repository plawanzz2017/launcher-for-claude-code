---
name: prompt-injection-defense
group: ai-governance-enterprise-security
description: "Defend AI systems against instructions hidden in web pages, documents, emails, and tool output: trust boundaries, capability limits, egress control, attack tests. Use when an LLM reads untrusted content."
keywords_th: ["ป้องกัน prompt injection", "คำสั่งแฝงในเอกสาร", "ข้อมูลภายนอกที่ AI อ่าน", "ทดสอบการโจมตี prompt", "ป้องกันข้อมูลรั่วจาก AI", "ความปลอดภัย LLM"]
keywords_en: ["indirect prompt injection", "OWASP LLM01", "jailbreak defense", "untrusted content", "exfiltration", "red team prompts"]
related: ["guardrail-engineering", "tool-call-validation", "agent-permission-management", "threat-modeling"]
---
# prompt-injection-defense

## When to use
- A RAG assistant or browsing agent ingests web pages, PDFs, or emails that third parties can write.
- An agent has tools that send data out or modify systems and also reads untrusted text.
- Preparing an authorized red-team test of an AI feature before release.

## When NOT to use
- Designing the full permission model for agents: use `agent-permission-management`.
- General threat analysis of a whole system: use `threat-modeling`.

## Procedure
1. Confirm authorization and scope for any attack testing; test only systems you are allowed to test.
2. Map data flows and mark every source as instruction-bearing (system, user) or data-only (retrieved text, tool output, file contents, email).
3. Check for the risky combination: access to private data, exposure to untrusted content, and a channel to send data out. Remove at least one leg.
4. Keep untrusted content in a clearly delimited data channel and state that it carries no authority. Treat this as a weak layer only.
5. Enforce limits outside the model: least-privilege tools, approval for sensitive actions, and egress controls (URL allowlist, no auto-rendered remote images or links carrying data).
6. Validate model output before acting on it, using schemas and policy checks.
7. Build an attack corpus (direct override, hidden text, encoded payloads, multi-step, tool-output injection, per OWASP LLM01 categories) and measure attack success rate per release.
8. Log suspected injection events with source and action blocked, without storing secrets.

## Output
A defense design (trust-boundary diagram, control list by layer), an attack corpus with results, residual-risk statement, and logging requirements.

## Verify
- An injected instruction in retrieved content cannot trigger a sensitive tool call without approval.
- No data-bearing outbound request reaches a non-allowlisted destination.
- Attack success rate is reported over repeated runs, not a single attempt.
