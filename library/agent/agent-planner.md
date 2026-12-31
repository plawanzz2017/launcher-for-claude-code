---
name: agent-planner
group: ai-ml-agent-engineering
description: "Designs the plan for a single AI agent: goal, success criteria, step breakdown, tool use, stop and replan rules, and an evaluation set. Pick it before building an agent loop."
keywords_th: ["วางแผนเอเจนต์", "ออกแบบ agent", "ขั้นตอนการทำงานของเอเจนต์", "เกณฑ์สำเร็จ", "เงื่อนไขหยุดทำงาน", "ออกแบบ agent loop", "แผนงาน AI", "ประเมินเอเจนต์"]
keywords_en: ["agent design", "task decomposition", "success criteria", "stop condition", "replanning", "agent loop", "plan and execute", "ReAct"]
related: ["agent-orchestrator", "agent-evaluation", "task-orchestration", "context-engineering"]
---
# agent-planner

## When to use
- A new agent must be specified from a vague goal into steps, tools and limits before any code is written.
- An existing agent loops, drifts off task or stops too early, and its plan structure needs redesign.
- Success must be defined as measurable checks instead of a general impression of good answers.

## When NOT to use
- Coordinating several agents and their handoffs: use `agent-orchestrator`.
- Scoring finished agent runs against a benchmark: use `agent-evaluation`.

## Procedure
1. Write the goal in one sentence, then the inputs, allowed tools, forbidden actions and the user who approves outward-facing steps.
2. Define success criteria as testable checks (for example, output schema valid, every claim has a source, cost under a stated cap).
3. Decompose into ordered steps. For each step record the precondition, tool, expected observation and failure signal.
4. Choose plan style: fixed pipeline when steps are known, plan-and-execute when they are mostly known, reactive loop when observations decide the next step.
5. Set loop controls: maximum iterations, token and time budget, repeated-action detection, and explicit replan triggers.
6. Decide memory: what stays in context, what is written to a file, what is dropped.
7. Create at least 10 evaluation cases including edge cases, tool failures and adversarial input. Pin model, temperature and tool versions.
8. Run the cases several times and record pass rate and cost with spread.

## Output
An agent spec (goal, criteria, step table, loop limits, memory policy), an evaluation case file and a baseline result table.

## Verify
- Each success criterion is checkable by a script or a fixed rubric, not by opinion.
- A simulated tool failure triggers the documented fallback and not an endless loop.
- Repeated runs give a pass rate whose spread is smaller than the difference you are claiming.
