---
name: project-planning
group: project-workflow-automation
description: "Builds a project plan covering scope, deliverables, WBS, schedule, resources, approvals and risks with a baseline. Use when starting or restructuring a project."
keywords_th: ["วางแผนโครงการ", "แผนงานโครงการ", "ขอบเขตงาน", "ผู้รับผิดชอบงาน", "ไทม์ไลน์โครงการ", "เส้นทางวิกฤต", "แผนการอนุมัติ"]
keywords_en: ["project plan", "project charter", "scope statement", "critical path", "RACI", "PERT estimate", "baseline", "stakeholder approval"]
related: ["work-breakdown-structure", "gantt-scheduling", "milestone-tracking", "resource-allocation"]
defers_to: ["worklog"]
---
# project-planning

## When to use
- A new project has a goal and deadline but no agreed scope, owners or schedule.
- An existing plan keeps slipping and needs re-baselining with clear approval gates.
- A workflow or automation rollout needs phases, handoffs and exception handling defined.

## When NOT to use
- Only decomposing deliverables into work packages: use `work-breakdown-structure`.
- Only drawing the dated schedule: use `gantt-scheduling`.

## Procedure
1. Write the objective, in-scope and out-of-scope lists, deliverables, constraints and assumptions; get the sponsor to confirm.
2. Identify stakeholders and approvers; build a RACI with exactly one accountable person per deliverable.
3. Decompose into work packages (hand off to `work-breakdown-structure` when detail is needed).
4. Estimate durations; for uncertain tasks use PERT expected = (optimistic + 4×most likely + pessimistic) / 6.
5. Set dependencies, find the critical path and total float, and place milestones and approval gates.
6. Assign resources and check load per person per week against availability.
7. List risks with probability, impact, owner and response; add a contingency buffer and state how it is consumed.
8. Define the change-control path, status cadence and the baseline for scope, date and cost.

## Output
A project plan document: scope statement, RACI, work package list, schedule with critical path, milestone and approval table, risk list, and baseline values.

## Verify
- Every deliverable maps to at least one work package and one accountable owner.
- No task lacks a predecessor or successor except start and finish.
- Resource load never exceeds availability in any week.
