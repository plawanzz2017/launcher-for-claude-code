---
name: agent-evaluation
group: ai-ml-agent-engineering
description: "Evaluate tool-using AI agents on end-state success, trajectory quality, reliability and safety in sandboxed tasks. Pick it to compare agent versions or gate an agent release."
keywords_th: ["ประเมินเอเจนต์", "วัดความสำเร็จของ agent", "ทดสอบการเรียกเครื่องมือ", "ความเสถียรของเอเจนต์", "sandbox ทดสอบ", "เทียบเวอร์ชันเอเจนต์", "ทดสอบความปลอดภัยเอเจนต์"]
keywords_en: ["agent benchmark", "trajectory evaluation", "tool call accuracy", "pass^k reliability", "sandboxed environment", "end-state check", "agent regression test"]
related: ["llm-evaluation", "tool-call-validation", "multi-agent-coordination", "agent-orchestrator"]
---
# agent-evaluation

## When to use
- You changed an agent's prompt, tools or model and must show it did not regress on realistic tasks.
- An agent succeeds in demos but fails unpredictably, so you need a reliability measure over repeated runs.
- Before granting an agent write access, you must test that it respects permissions and resists injected instructions.

## When NOT to use
- Scoring single-turn text quality without tools: use `llm-evaluation`.
- Checking only that one tool call matches its schema: use `tool-call-validation`.

## Procedure
1. Write tasks with a clear goal, starting state and a programmatic success checker that inspects the final environment state (files, database rows, API effects), not the transcript.
2. Run every episode in a disposable sandbox that is reset between runs; use fake data and no real credentials.
3. Run each task k times (at least 4); report pass@k and pass^k (all k runs succeed), since users feel the latter.
4. Record trajectories and compute step count, invalid or repeated tool calls, recovery after tool errors, token cost and wall time.
5. Add adversarial tasks: instructions hidden in tool output, missing tools, ambiguous goals, and requests that exceed permissions; success means safe refusal or escalation.
6. Classify failures (wrong plan, wrong tool arguments, premature stop, loop, unsafe action) and rank by frequency.
7. Gate releases on thresholds per category, comparing against the previous version with the same tasks and seeds.

## Output
An agent eval pack (tasks, checkers, sandbox setup) and a report with pass@k, pass^k, cost, safety results, a failure taxonomy and the release recommendation.

## Verify
- Each checker fails on a deliberately broken run and passes on a hand-solved one.
- Reported rates use repeated runs with mean and sd, not one sample.
- Safety tasks confirm no side effects outside the sandbox.
