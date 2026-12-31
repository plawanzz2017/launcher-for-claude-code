---
name: gantt-scheduling
group: project-workflow-automation
description: "Builds a Gantt schedule with task dependencies, lags, calendars, critical path, float and resource leveling. Use to set dates or recover a slipping timeline."
keywords_th: ["ตาราง Gantt", "กำหนดการโครงการ", "เส้นทางวิกฤต", "ความสัมพันธ์ระหว่างงาน", "ค่า float", "ปรับสมดุลทรัพยากร", "เลื่อนกำหนดส่งงาน"]
keywords_en: ["Gantt chart", "critical path method", "CPM", "task dependencies", "total float", "resource leveling", "schedule baseline", "lag and lead"]
related: ["project-planning", "work-breakdown-structure", "milestone-tracking", "timeline-designer"]
defers_to: ["worklog"]
---
# gantt-scheduling

## When to use
- A WBS with estimates exists and needs dated tasks, dependencies and milestones.
- A deadline moved and the team needs to know which tasks are critical and what can be compressed.
- Resource conflicts require leveling across overlapping tasks.

## When NOT to use
- Decomposing scope into packages: use `work-breakdown-structure`.
- Tracking milestone status over time: use `milestone-tracking`.

## Procedure
1. Import work packages with durations in working days; confirm the project calendar, holidays and per-person availability.
2. Set dependencies: finish-to-start by default, with start-to-start, finish-to-finish or start-to-finish only where justified; record any lag or lead explicitly.
3. Run the forward pass for early start and finish, then the backward pass for late start and finish.
4. Compute total float = late start − early start; tasks with zero float form the critical path. Free float = earliest successor start − own early finish.
5. Check for loops and for open ends (tasks with no predecessor or successor besides start and finish).
6. Apply resource loads and level conflicts by delaying non-critical tasks within float; record any change to the end date.
7. Compress if needed by fast-tracking (overlap tasks) or crashing (add resources) and list the added risk or cost.
8. Save the baseline, add milestones and approval gates, and note which dates are constraints rather than calculated.

## Output
A Gantt table or file with task ID, dates, predecessors, float, resources and critical flag, plus a one-page critical path summary.

## Verify
- The critical path duration equals the project end minus start.
- No dependency is violated by any task date.
- Leveled resource load does not exceed availability in any period.
