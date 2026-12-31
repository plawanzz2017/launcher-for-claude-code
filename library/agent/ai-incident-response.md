---
name: ai-incident-response
group: ai-governance-enterprise-security
description: "Run response to AI incidents such as harmful output, data leakage, prompt injection or model misbehavior: triage, containment, evidence, notification and lessons learned."
keywords_th: ["รับมือเหตุการณ์ AI", "AI ตอบข้อมูลรั่ว", "prompt injection เกิดขึ้นแล้ว", "ระงับระบบ AI", "แจ้งเหตุละเมิดข้อมูล", "สอบสวนเหตุการณ์", "บทเรียนหลังเหตุการณ์"]
keywords_en: ["AI incident triage", "containment kill switch", "model rollback", "evidence preservation", "breach notification", "post-incident review", "severity classification"]
related: ["incident-response", "prompt-injection-defense", "audit-logging", "root-cause-analysis"]
---
# ai-incident-response

## When to use
- A chatbot exposed personal or confidential data to the wrong user.
- An agent took an unauthorized action after a poisoned document or prompt injection.
- A model update caused harmful or discriminatory output reaching customers.

## When NOT to use
- Conventional server or network intrusions with no AI component: use `incident-response`.
- Hardening against injection before any incident: use `prompt-injection-defense`.

## Procedure
1. Declare the incident, assign an incident commander and scribe, and classify severity by data exposed, users affected and reversibility.
2. Contain first: disable the feature flag or tool permissions, revoke exposed keys, pause the agent. Prefer reversible containment such as a kill switch or rollback to the previous pinned model and prompt version.
3. Preserve evidence before changes: prompts, retrieved passages, tool calls, outputs, model and config versions, timestamps. Hash and copy to restricted storage.
4. Scope impact by querying logs for the same pattern across users and time; list affected data subjects and systems.
5. Determine notification duties with legal and the data-protection officer. The applicable deadlines and regulators must be confirmed per jurisdiction and contract.
6. Find root cause across layers: prompt, retrieval permissions, tool scope, model change, missing gate.
7. Remediate, add a regression test reproducing the incident, and confirm it fails before the fix and passes after.
8. Hold a blameless review within an agreed number of days and track actions to closure.

## Output
Incident record: timeline, severity, impact list, evidence index, root cause, notification decisions, corrective actions with owners and dates.

## Verify
- Evidence hashes were taken before any configuration change.
- The regression test reproduces the original failure on the old version.
- Every affected user or system in the logs appears in the impact list.
