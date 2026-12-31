---
name: workflow-design
group: project-workflow-automation
description: "Design a business workflow with roles, approvals, gateways, SLAs and exception paths in BPMN-style, before building it. Use when a process must be modeled and agreed first."
keywords_th: ["ออกแบบเวิร์กโฟลว์", "ผังกระบวนการ", "ขั้นตอนอนุมัติ", "swimlane", "กรณีข้อยกเว้น", "ผู้รับผิดชอบแต่ละขั้น"]
keywords_en: ["BPMN 2.0", "swimlane diagram", "exclusive gateway", "approval routing", "exception path", "process flow design"]
related: ["bpmn-generator", "business-process-modeling", "approval-workflow", "process-optimization"]
---
# workflow-design

## When to use
- A manual process (leave request, purchase approval, change request) must be turned into a defined flow.
- Stakeholders disagree about who approves what and the order of steps.
- An existing flow has delays and needs a redesigned path with clear SLAs.

## When NOT to use
- Implementing and scheduling the flow in a tool: use `workflow-automation`.
- Only drawing a BPMN file from a finished description: use `bpmn-generator`.

## Procedure
1. Define scope: trigger event, end states, in-scope and out-of-scope cases, and the owner of the process.
2. Interview or read records to capture the as-is steps, volumes and the actual cycle time per step.
3. List roles and put each step in a swimlane with exactly one responsible role; apply segregation of duties so the requester cannot approve their own request.
4. Model with BPMN 2.0 elements: start/end events, tasks, exclusive gateways (XOR) for decisions with a default branch, parallel gateways (AND) with a matching join, timer boundary events for deadlines.
5. Specify approval rules: threshold conditions, delegation when absent, escalation timers, rejection and rework loops with a maximum iteration count.
6. Define data per step: required inputs, validation rules, outputs, and what is recorded for audit.
7. Walk through the model with test cases: happy path, rejection, timeout, missing data, duplicate submission, approver unavailable.
8. Get sign-off from the process owner and record open decisions.

## Output
A workflow specification: scope, role list, BPMN diagram, step table (step, role, input, rule, SLA, output), approval and escalation matrix, and the exception catalog.

## Verify
- Every gateway branch leads to an end state, and every parallel split has a join.
- No step lacks an owner, and no one approves their own request.
- Each walk-through case ends in a defined outcome with no dead end or infinite loop.
