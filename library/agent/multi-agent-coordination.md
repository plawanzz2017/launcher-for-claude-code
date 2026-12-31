---
name: multi-agent-coordination
group: ai-ml-agent-engineering
description: "Design how multiple LLM agents split work, hand off, share state and stop: roles, message schemas, ownership, budgets and tracing. Pick it when one agent is not enough."
keywords_th: ["หลายเอเจนต์ทำงานร่วมกัน", "แบ่งงานให้ agent", "ส่งต่องานระหว่างเอเจนต์", "ออกแบบ orchestrator", "ป้องกัน agent วนลูป", "สถานะร่วม", "ควบคุมงบ token"]
keywords_en: ["multi-agent system", "agent handoff schema", "supervisor worker pattern", "shared state ownership", "agent deadlock loop", "parallel subagents", "agent tracing"]
related: ["agent-orchestrator", "task-orchestration", "agent-planner", "agent-evaluation"]
---
# multi-agent-coordination

## When to use
- A task has independent subtasks (research, coding, review) that could run in parallel with separate contexts.
- A multi-agent prototype loops, duplicates work or overwrites each other's outputs.
- You need to decide whether splitting into agents is worth the extra cost over one agent.

## When NOT to use
- Sequencing steps for a single agent: use `agent-planner`.
- Scheduling generic jobs without LLM roles: use `task-orchestration`.

## Procedure
1. Establish a single-agent baseline on the target tasks; split only if parallelism, context isolation or distinct tool permissions justify the extra tokens.
2. Choose a topology (supervisor and workers, pipeline, or debate) and define each role's goal, tools and permissions with least privilege.
3. Define handoff messages as typed JSON schemas (task, inputs, constraints, expected output, deadline) and validate them on receipt.
4. Assign one owner per shared artifact; use append-only logs or locking so two agents never write the same file or record.
5. Pass conclusions, not full transcripts, between agents to protect context budgets.
6. Set termination rules: max turns, token and cost budget, timeout, and loop detection (repeated identical messages or tool calls) with escalation to a human.
7. Trace every message with a correlation ID, agent and tool so a failed run can be replayed.
8. Compare against the baseline on success rate, cost and latency over repeated runs.

## Output
A coordination design: role table, topology diagram, handoff schemas, state ownership map, budget and stop rules, and the comparison against the single-agent baseline.

## Verify
- A forced-failure test (a worker returns malformed output or hangs) ends in recovery or escalation, not a silent loop.
- No artifact has more than one writer in the ownership map.
- The multi-agent version beats the baseline on a stated metric, or the split is dropped.
