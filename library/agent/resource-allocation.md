---
name: resource-allocation
group: project-workflow-automation
description: "Assign people, hours and equipment to project tasks, level over-allocation and produce a traceable allocation plan. Use when staffing a plan or resolving overload."
keywords_th: ["จัดสรรทรัพยากร", "จัดคนเข้าโครงการ", "คนล้นงาน", "ภาระงานทีม", "แผนกำลังคน", "resource leveling"]
keywords_en: ["resource leveling", "utilization rate", "over-allocation", "resource histogram", "staffing plan", "FTE assignment"]
related: ["capacity-planning", "workforce-planning", "gantt-scheduling", "project-planning"]
defers_to: ["worklog"]
---
# resource-allocation

## When to use
- A new project plan needs named owners and hours per task before kickoff.
- A person or team shows more than 100% load in some week and the schedule must be rebalanced.
- Two projects compete for the same scarce skill and a priority-based split is needed.

## When NOT to use
- Long-range headcount or hiring forecasts: use `workforce-planning`.
- Building the task schedule itself: use `gantt-scheduling`.

## Procedure
1. Collect the task list with effort estimates (person-hours) and dependencies; confirm the source (WBS or backlog export).
2. Build the availability calendar per person: working days minus public holidays, leave and fixed meetings. Available hours = days x daily hours x focus factor (confirm the factor with the owner).
3. Build a skills matrix and map each task to the people qualified for it.
4. Assign tasks and compute weekly utilization = assigned hours / available hours. Flag anyone above 100%.
5. Resolve overload in this order: use float on non-critical tasks (smoothing), then delay within total float (leveling), then add or swap resources. Never move critical-path tasks without recording the end-date impact.
6. Recompute the critical path and the finish date after leveling.
7. Get owner or approver sign-off on each assignment and record the decision.
8. Set a re-check cadence (weekly) and a trigger for rebalancing, for example utilization above 90% for 2 consecutive weeks.

## Output
An allocation table (task, owner, hours per week, start, finish, approver), a utilization histogram per person, a list of conflicts with the chosen resolution, and the finish-date delta against the baseline.

## Verify
- Sum of assigned hours per task equals its estimate.
- No person exceeds 100% in any week after leveling, and leave and holidays are excluded.
- Every task has exactly one accountable owner and a qualified skill match.
