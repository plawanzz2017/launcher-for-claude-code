---
name: work-breakdown-structure
group: project-workflow-automation
description: "Decomposes project scope into a numbered WBS of deliverables and work packages with a WBS dictionary and owners. Use when scope must be estimable and assignable."
keywords_th: ["โครงสร้างการแบ่งงาน", "WBS", "แตกงานย่อย", "work package", "พจนานุกรม WBS", "แบ่งขอบเขตโครงการ", "กำหนดผู้รับผิดชอบงาน"]
keywords_en: ["WBS", "work packages", "WBS dictionary", "100% rule", "deliverable decomposition", "control account", "scope breakdown", "WBS numbering"]
related: ["project-planning", "gantt-scheduling", "resource-allocation", "project-budgeting"]
defers_to: ["worklog"]
---
# work-breakdown-structure

## When to use
- A project scope statement exists but tasks are not yet estimable or assignable.
- Cost or effort estimates keep missing work because scope was never fully decomposed.
- A contractor or team needs a clear deliverable list with acceptance criteria.

## When NOT to use
- Setting dates, dependencies and the critical path: use `gantt-scheduling`.
- Writing the overall plan with approvals and risks: use `project-planning`.

## Procedure
1. Take the approved scope statement and deliverable list as the root (level 1 = project).
2. Choose the decomposition axis (deliverable, phase or area) and keep it consistent within each branch.
3. Break down until each work package can be estimated, assigned to one owner and verified; use effort-range heuristics such as 8 to 80 hours only as a guide and confirm with the team.
4. Apply the 100% rule: the children of every node must cover all of the parent's scope and nothing outside it. Check for overlaps between siblings.
5. Number hierarchically (1, 1.1, 1.1.1) and use nouns for deliverables, verbs only at work-package level.
6. Write a WBS dictionary entry per package: description, acceptance criteria, owner, inputs, estimate, assumptions.
7. Add management work (reviews, approvals, handover) as explicit packages.
8. Map packages to cost accounts or the project checklist.

## Output
An indented WBS table (ID, name, level, owner, estimate) plus the WBS dictionary with acceptance criteria.

## Verify
- Sum of child estimates equals the parent estimate at every level.
- Each leaf has exactly one owner and a testable acceptance criterion.
- Every scope-statement deliverable appears in the WBS, and nothing in the WBS lacks scope backing.
