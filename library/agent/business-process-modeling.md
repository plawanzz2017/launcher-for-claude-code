---
name: business-process-modeling
group: project-workflow-automation
description: "Model As-Is and To-Be business processes with swimlanes, SIPOC and BPMN 2.0 notation, including owners, handoffs and KPIs. Pick it to document or redesign how work flows."
keywords_th: ["แผนภาพกระบวนการ", "โมเดลกระบวนการธุรกิจ", "กระบวนการปัจจุบัน", "กระบวนการใหม่", "swimlane", "ขั้นตอนการทำงาน", "จุดส่งต่องาน"]
keywords_en: ["As-Is To-Be", "SIPOC", "swimlane diagram", "process map", "BPMN 2.0", "handoff", "process owner"]
related: ["bpmn-generator", "workflow-design", "process-mining", "erp-process-mapping"]
---
# business-process-modeling

## When to use
- Documenting how an order-to-cash or leave-request process runs today before automating it.
- Designing a To-Be process and comparing it against the As-Is.
- Aligning departments on who owns each handoff.

## When NOT to use
- Only a BPMN XML file must be produced: use `bpmn-generator`.
- Process is derived from system event logs: use `process-mining`.

## Procedure
1. Fix scope with a SIPOC table (Supplier, Input, Process, Output, Customer); name the start and end trigger events.
2. Interview doers, not only managers; collect the real path and the exceptions, and record sources.
3. List roles and systems as swimlanes; every task belongs to exactly one lane.
4. Draw with BPMN 2.0 elements: start/end events, tasks, exclusive (XOR), parallel (AND) and inclusive (OR) gateways, message flows between pools.
5. Annotate each task with owner, input/output data, system, and measured duration; label durations as estimated or measured.
6. Mark pain points: rework loops, waiting, duplicate entry, handoffs across lanes.
7. Draw the To-Be with changes numbered, and define KPIs (cycle time, first-pass yield, rework rate) with baseline values.
8. Get the process owner to review the diagram and sign off the exceptions list.

## Output
As-Is and To-Be diagrams, SIPOC table, task-detail table (owner, system, duration), pain-point list, and KPI baseline sheet.

## Verify
- Every gateway has labeled outgoing paths covering all conditions, including default.
- Each task has one owner and every path reaches an end event.
- A doer from each lane confirmed the As-Is matches actual practice.
