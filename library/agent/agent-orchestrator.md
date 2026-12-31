---
name: agent-orchestrator
group: ai-ml-agent-engineering
description: "Plans and coordinates several agents: task split, worker choice, data contracts, state, retries and result merging. Pick it when one job needs multiple specialized agents."
keywords_th: ["ประสานงานหลายเอเจนต์", "ออกแบบ multi-agent", "แบ่งงานให้เอเจนต์", "ส่งต่องานระหว่างเอเจนต์", "ควบคุมสถานะงาน", "รวมผลลัพธ์เอเจนต์", "เอเจนต์หลัก", "เวิร์กโฟลว์ AI"]
keywords_en: ["multi-agent", "supervisor agent", "subagent delegation", "handoff contract", "workflow state machine", "fan-out fan-in", "retry policy", "agent topology"]
related: ["multi-agent-coordination", "task-orchestration", "agent-planner", "human-approval-gate"]
---
# agent-orchestrator

## When to use
- A task has independent parts (research, code, review) that specialized workers can run in parallel.
- Workers pass results to each other and the handoff format keeps breaking.
- A long-running agent flow needs state, retries, budget limits and a clear stop condition.

## When NOT to use
- Planning the steps of one single agent: use `agent-planner`.
- Choosing which one tool to call for a step: use `tool-router`.

## Procedure
1. State the goal and measurable success criteria. Confirm available tools, permissions and the cost or time budget.
2. Split into subtasks. Mark each as independent (fan-out) or dependent, and draw the dependency graph; reject cycles.
3. Assign a worker per subtask with the minimum tool set and permission it needs. Destructive or outward-facing actions route through a human approval step.
4. Define a data contract for every handoff: JSON schema, required fields, units, and a version field. Validate at each boundary.
5. Define orchestrator state (pending, running, done, failed, blocked) with per-task timeout, max retries, backoff and idempotency keys.
6. Decide the merge rule for conflicting worker outputs, and where a verifier worker checks claims against sources.
7. Log each step with task id, inputs hash, output, tokens and latency for replay.
8. Build a small evaluation set and run it repeatedly to measure variance.

## Output
A workflow spec (graph, worker roster, contracts, state and retry table), an evaluation set, and a run-log template.

## Verify
- Every handoff payload passes its schema; a malformed one is rejected, not passed on.
- A forced worker failure ends in retry, fallback or escalation, never a silent hang or partial answer.
- Repeated runs of the same input show acceptable output spread and stay under the budget.
