---
name: issue-tracking
group: project-workflow-automation
description: "Set up and run an issue log with severity, owner, SLA, escalation and aging for a project or workflow. Use when problems must be triaged and closed with an audit trail."
keywords_th: ["ติดตามปัญหา", "บันทึก issue", "ทะเบียนปัญหา", "ระดับความรุนแรง", "ยกระดับปัญหา", "ปิดงานค้าง", "SLA แก้ไข"]
keywords_en: ["issue log", "severity priority matrix", "escalation path", "issue aging", "SLA breach", "Jira JQL", "ticket lifecycle"]
related: ["bug-triage", "risk-register", "root-cause-analysis", "decision-log"]
defers_to: ["diagnose"]
---
# issue-tracking

## When to use
- A project needs a single log where problems are recorded, owned and closed.
- Open tickets are piling up and need triage by severity, aging and SLA.
- An issue keeps recurring and needs escalation rules and a review cadence.

## When NOT to use
- Debugging the technical cause of a failing program: use `diagnose`.
- Anticipating problems that have not happened yet: use `risk-register`.

## Procedure
1. Separate issues (already happening) from risks (may happen) and from change requests; move misfiled items to the right log.
2. Define required fields: ID, title, description, reporter, owner, severity, priority, status, created date, due date, linked task or milestone, resolution.
3. Define a status lifecycle (New, Triaged, In progress, Blocked, Resolved, Closed) with allowed transitions and who may approve each one.
4. Build a severity x urgency matrix and map it to target response and resolution times; confirm the SLA values with the project owner.
5. Triage new items: de-duplicate, assign one owner, set priority, link the blocked milestone.
6. Compute aging = today - created date, and flag items past due or stuck in Blocked beyond the agreed limit; escalate along a named path (owner, lead, sponsor).
7. Track metrics: open count by severity, mean time to resolve, reopen rate, SLA breach count. If using Jira or similar, write the filter query and confirm field names against the actual instance.
8. Hold a weekly review and record decisions.

## Output
An issue register with the field schema, the severity/SLA table, the escalation path, and a weekly summary of open, closed, overdue and escalated items.

## Verify
- Every open issue has exactly one owner and a due date.
- No issue skips a lifecycle state or closes without a recorded resolution.
- Counts in the summary match the register after filtering.
