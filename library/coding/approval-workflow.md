---
name: approval-workflow
group: project-workflow-automation
description: "Design or audit multi-level approval chains with amount thresholds, delegation, escalation and audit trail. Pick it when a request must be routed to approvers with controls."
keywords_th: ["ขั้นตอนอนุมัติ", "ผังอนุมัติ", "อนุมัติใบขอซื้อ", "ลำดับผู้อนุมัติ", "มอบอำนาจอนุมัติ", "เกินวงเงินอนุมัติ", "ส่งต่อผู้อนุมัติ"]
keywords_en: ["approval chain", "routing rules", "delegation of authority", "escalation SLA", "segregation of duties", "multi-level approval", "approver"]
related: ["approval-matrix", "human-approval-gate", "workflow-design", "audit-logging"]
---
# approval-workflow

## When to use
- Designing a purchase request flow where routing depends on amount thresholds and department.
- Adding delegation and escalation for absent or unresponsive approvers.
- Auditing an existing approval chain for self-approval or skipped steps.

## When NOT to use
- Only the authority-limit table is needed: use `approval-matrix`.
- An AI agent must pause for human consent before an action: use `human-approval-gate`.

## Procedure
1. Identify request type, requester, required fields, and threshold values; confirm thresholds with the process owner, never assume them.
2. Build a role x condition table mapping each case to approver(s); mark each stage sequential, parallel (all-of-N) or any-of-N.
3. Enforce segregation of duties: requester is never an approver, and delegation cannot create self-approval.
4. Define allowed states and transitions only: Draft, Submitted, In Review, Approved, Rejected, Returned, Cancelled, Expired.
5. Set SLA timers, reminder interval, escalation target, and delegation with start/end dates.
6. Define exception paths: rejection with mandatory reason, resubmission after amount change restarts from stage 1, approver left the company, conflicting parallel votes.
7. Specify audit fields per decision: actor, timestamp, decision, comment, request version.
8. Write test cases at boundary amounts (equal to threshold, threshold plus smallest unit), timeouts and delegation overlap.

## Output
State diagram, approval routing table, exception test-case table, and audit-log field specification.

## Verify
- Every amount value routes to exactly one chain with no gap or overlap at thresholds.
- Every non-final state has an exit, including on timeout.
- No path lets the requester or their delegate approve their own request.
