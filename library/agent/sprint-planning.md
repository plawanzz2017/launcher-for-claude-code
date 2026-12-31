---
name: sprint-planning
group: project-workflow-automation
description: "Plan a sprint: set a goal, size backlog items, compute capacity from velocity and availability, and commit a scoped sprint backlog. Use when starting or re-baselining an iteration."
keywords_th: ["วางแผนสปรินต์", "สปรินต์แพลนนิ่ง", "เป้าหมายสปรินต์", "ความจุทีม", "velocity ทีม", "จัดงานเข้าสปรินต์", "ประเมิน story point"]
keywords_en: ["sprint goal", "team capacity", "velocity", "story points", "sprint backlog", "iteration planning", "commitment"]
related: ["backlog-prioritization", "capacity-planning", "project-planning", "milestone-tracking"]
defers_to: ["worklog"]
---
# sprint-planning

## When to use
- A new sprint starts and the team needs a sprint goal and a committed backlog.
- A mid-sprint scope change forces re-baselining against remaining capacity.
- Velocity has drifted and the team must resize what it can commit to.

## When NOT to use
- Ranking or grooming items before a sprint: use `backlog-prioritization`.
- Long-range dated schedules with task bars: use `gantt-scheduling`.

## Procedure
1. Collect inputs: ordered backlog, last 3 sprints' completed points (velocity), sprint length in working days, and named owners.
2. Compute capacity per person: (working days - leave - ceremonies) x focus factor (commonly 0.6-0.8; confirm the team's own value). Sum to team hours.
3. Set forecast points = mean of last 3 velocities; flag if standard deviation exceeds about 25% of mean, since the forecast is then weak.
4. Draft a one-sentence sprint goal that a stakeholder could test as met or not met.
5. Pull items from the top of the backlog until the forecast is reached. Each item must have acceptance criteria and a Definition of Ready check; split any item larger than about half the sprint.
6. Break items into tasks with hour estimates and compare the sum with capacity; keep a buffer for bugs and unplanned work.
7. Record every cross-team dependency and approval needed, with owner and date, and mark items blocked until resolved.
8. Publish the plan with owners, and agree on what is dropped first if capacity shrinks.

## Output
A sprint plan document: goal, capacity table per person, forecast vs committed points, sprint backlog table (ID, estimate, owner, acceptance criteria, dependency), risks and the drop-first list.

## Verify
- Committed points do not exceed forecast and task hours do not exceed computed capacity.
- Every item has a single named owner and acceptance criteria.
- The sprint goal is testable and each blocked item has a dependency owner and date.
