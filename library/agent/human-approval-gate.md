---
name: human-approval-gate
group: ai-governance-enterprise-security
description: "Design approval gates where a named human must authorize high-risk AI actions, with thresholds, evidence shown and logging. Pick it for agents that write, pay or delete."
keywords_th: ["ขั้นตอนอนุมัติโดยคน", "ให้คนอนุมัติก่อน AI ทำ", "ควบคุมการกระทำของ agent", "อนุมัติก่อนส่ง", "จุดตรวจสอบโดยมนุษย์", "แยกหน้าที่ผู้อนุมัติ", "บันทึกการอนุมัติ"]
keywords_en: ["approval checkpoint", "high-risk action gating", "four-eyes principle", "agent write actions", "approver identity", "rubber-stamping", "escalation timeout"]
related: ["human-in-the-loop", "approval-workflow", "agent-permission-management", "approval-matrix"]
---
# human-approval-gate

## When to use
- An AI agent can send external emails, change records, move money or delete data and needs a mandatory human checkpoint.
- Auditors ask who approved a specific AI-initiated change and what they saw.
- Approvers click approve without reading and the gate needs redesign.

## When NOT to use
- General business approval routing with no AI action: use `approval-workflow`.
- Choosing where humans review model output in a workflow: use `human-in-the-loop`.

## Procedure
1. Inventory agent actions and classify them by reversibility, blast radius and data sensitivity. Gate irreversible, external-facing and financial actions.
2. Define thresholds as explicit rules (amount, record count, recipient domain, environment) rather than model-judged risk.
3. Specify the approval payload: exact action, parameters, affected objects, diff or preview, source of the request. The approver sees what will execute, not a summary written by the model.
4. Bind the approval to the exact payload hash so changed parameters invalidate it. Expire stale approvals.
5. Enforce separation of duties: requester and approver differ, and approver rights come from the identity provider, not from text in the prompt.
6. Define timeout behavior as deny, plus an escalation path and an emergency override with after-the-fact review.
7. Measure rubber-stamping: approval rate, median review time and sampled re-reviews.
8. Write an immutable log: approver, time, payload hash, decision, reason.

## Output
Gate specification (action classes, thresholds, payload format, roles), test evidence for each deny path, and the audit-log schema.

## Verify
- Altering parameters after approval blocks execution.
- The agent cannot self-approve or approve through a second account.
- Timeout and error paths deny rather than allow.
