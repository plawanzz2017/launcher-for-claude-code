---
name: project-closure
group: project-workflow-automation
description: "Close a project formally: acceptance sign-off, open-item handover, budget and contract closure, lessons learned, archive and access revocation. Pick it at the end of a project or phase."
keywords_th: ["ปิดโครงการ", "ส่งมอบงาน", "ตรวจรับงาน", "บทเรียนที่ได้รับ", "สรุปโครงการ", "ปิดสัญญา", "เอกสารปิดโครงการ"]
keywords_en: ["project closeout", "acceptance sign-off", "lessons learned", "handover", "closure report", "final budget reconciliation", "archive"]
related: ["milestone-tracking", "project-status-report", "decision-log", "risk-register"]
defers_to: ["worklog"]
---
# project-closure

## When to use
- A project has delivered and needs formal acceptance and handover to operations.
- A phase gate requires a closure report before funding is released.
- Terminating a project early and documenting why and what remains.

## When NOT to use
- Ongoing progress reporting: use `project-status-report`.
- Only a risk review is needed: use `risk-register`.

## Procedure
1. Compare delivered scope with the baseline scope and each acceptance criterion; record pass, fail or waived with approver name.
2. List open defects, change requests and risks; assign each an owner and due date in the operations backlog.
3. Reconcile final cost with the approved budget: variance = actual cost - budget; confirm all invoices, accruals and purchase orders are closed with finance.
4. Close contracts with vendors: confirm deliverables received, warranty dates, and final payment conditions.
5. Complete handover: documentation, runbooks, support contacts, training, and knowledge transfer sessions.
6. Collect lessons learned from the team and stakeholders; record what to repeat, what to change, and evidence.
7. Archive artifacts with retention periods per policy; do not delete project data without explicit authorization, and plan access revocation for project accounts and shared folders.
8. Obtain sponsor sign-off on the closure report and release team resources.

## Output
Closure report with acceptance matrix, final budget variance, open-item handover list with owners, lessons-learned register, archive index, and sign-off page.

## Verify
- Every acceptance criterion has a recorded status and approver.
- Final cost figures match the finance ledger and no open commitments remain.
- Every open item has a named owner outside the project team.
