---
name: milestone-tracking
group: project-workflow-automation
description: "Define project milestones with exit criteria, then track baseline vs forecast dates, slip and gate status. Use for schedule control and early warning of delays."
keywords_th: ["ติดตามหมุดหมาย", "milestone โครงการ", "เหตุการณ์สำคัญ", "ความล่าช้า", "เทียบแผนกับจริง", "gate review", "กำหนดส่งมอบ"]
keywords_en: ["milestone trend analysis", "baseline vs forecast", "schedule slippage", "stage gate", "SPI", "deliverable due date"]
related: ["gantt-scheduling", "project-status-report", "dependency-tracking", "project-planning"]
defers_to: ["worklog"]
---
# milestone-tracking

## When to use
- A plan needs a short list of checkpoints with objective completion criteria.
- A sponsor asks whether the project is still on track for the committed delivery date.
- A gate review (design freeze, UAT start, go-live) needs evidence that entry criteria are met.

## When NOT to use
- Building the detailed schedule: use `gantt-scheduling`.
- Writing the periodic report for sponsors: use `project-status-report`.

## Procedure
1. List milestones as zero-duration events tied to a deliverable or approval, each with an owner and written exit criteria.
2. Freeze the baseline date for each milestone and keep it unchanged; record forecast dates separately.
3. Link each milestone to its predecessor tasks and mark which lie on the critical path.
4. At each review compute slip = forecast date - baseline date (in working days) and the change since the last review.
5. Keep a milestone trend table (review date x forecast date) to see drift direction; a line moving upward means repeated slipping.
6. Where cost data exists, compute SPI = EV / PV and compare it with the milestone view; confirm the earned-value rules (0/100, 50/50 or percent) with the owner.
7. Mark each milestone Met, On track, At risk or Missed using thresholds agreed in advance, for example slip above 5 working days is At risk.
8. For every At risk item record the cause, the recovery action, the owner and the new forecast, and log any baseline change request with approver.

## Output
A milestone register (ID, deliverable, owner, baseline, forecast, slip, status, criteria met Y/N), a trend table, and an action list for At risk and Missed items.

## Verify
- Baseline dates are unchanged from the approved plan unless a change request is logged.
- Milestones marked Met have evidence for every exit criterion.
- Slip arithmetic uses the same calendar (working vs calendar days) throughout.
