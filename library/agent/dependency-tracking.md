---
name: dependency-tracking
group: project-workflow-automation
description: "Map and monitor task, team and system dependencies, find the critical path and blocked items, and set escalation owners. Use when delivery depends on other teams or sequenced work."
keywords_th: ["ติดตาม dependency", "งานที่ต้องรอกัน", "งานติดขัด", "เส้นทางวิกฤต", "ความเชื่อมโยงระหว่างงาน", "ผู้ขัดขวางงาน", "แผนที่ dependency"]
keywords_en: ["critical path", "blocked tasks", "predecessor successor", "dependency map", "cross-team dependencies", "float slack", "blockers"]
related: ["gantt-scheduling", "milestone-tracking", "risk-register", "work-breakdown-structure"]
defers_to: ["worklog"]
---
# dependency-tracking

## When to use
- A release depends on deliverables from other teams or vendors with their own dates.
- Tasks are slipping and the team needs to see which delays actually move the end date.
- A program kickoff needs a dependency register before commitments are made.

## When NOT to use
- Building the full dated schedule chart: use `gantt-scheduling`.
- Logging and scoring general project risks: use `risk-register`.

## Procedure
1. List work items from the work breakdown structure or tracker export, each with ID, owner and estimated duration.
2. For every item record predecessors and the link type: finish-to-start, start-to-start, finish-to-finish or start-to-finish, plus any lag.
3. Mark external dependencies (other team, vendor, approval, environment) separately with a named contact and a promised date.
4. Run a forward and backward pass to get earliest/latest start and finish; float = late start - early start. Items with zero float form the critical path.
5. Detect circular links (topological sort fails) and resolve them before publishing.
6. Flag blocked items: predecessor late or unconfirmed, and compute the downstream items it pushes out.
7. Define escalation rules: who is told when float drops below a stated threshold, and by when.
8. Set a review cadence and update the register after each status check.

## Output
A dependency register (ID, predecessor, link type, lag, owner, promised date, float, status), the critical path listed in order, and a blocked-items list with escalation owner.

## Verify
- The dependency graph has no cycles and every item has at least one link or an explicit note that it is independent.
- Critical path duration equals the planned end date minus start date.
- Each external dependency has a named contact and a dated commitment.
