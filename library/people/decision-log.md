---
name: decision-log
group: communication-collaboration
description: "Create or update a decision log recording each decision's context, options, rationale, decider, date and status. Pick it when decisions must stay traceable and revisitable later."
keywords_th: ["บันทึกการตัดสินใจ", "ทะเบียนมติ", "เหตุผลที่เลือกทางนี้", "ประวัติการตัดสินใจโครงการ", "ผู้อนุมัติและวันที่", "ติดตามการเปลี่ยนแปลงการตัดสินใจ"]
keywords_en: ["decision register", "ADR", "rationale record", "decision history", "RAPID decider", "audit trail of decisions"]
related: ["collaboration-summary", "meeting-minutes", "action-item-extraction", "risk-register"]
defers_to: ["worklog"]
---
# decision-log

## When to use
- A project needs a traceable record of why a vendor, scope or design option was chosen.
- Stakeholders keep reopening a settled question and need the original rationale.
- A meeting ended with several decisions that must be logged with owners.

## When NOT to use
- Summarizing a whole meeting: use `collaboration-summary`.
- Tracking uncertain future threats: use `risk-register`.

## Procedure
1. Define the log format with the team: ID (D-001 style), date, title, status (proposed, approved, superseded, rejected), and where it is stored.
2. For each decision capture context or problem, options considered with pros and cons, chosen option, rationale, and the criteria used.
3. Record the decider and consulted parties (a RACI or RAPID role set), and the approval date as an absolute date.
4. Note consequences: cost, schedule, scope and risk impacts, and any follow-up action with owner and due date.
5. Link evidence: meeting notes, ticket, quote, document version; avoid pasting sensitive data.
6. Handle changes by adding a new entry marked as superseding the old ID; never overwrite or delete history.
7. Add a review date or revisit trigger for decisions based on assumptions that may change.
8. Send entries to the decider for confirmation before marking them approved.

## Output
A decision log table or file with one entry per decision (ID, date, title, context, options, choice, rationale, decider, impact, status, links, review date).

## Verify
- Each entry has a named decider, an absolute date and a status.
- The rationale refers to the criteria or evidence, not just the choice.
- Superseded decisions point to their replacements and nothing was silently overwritten.
