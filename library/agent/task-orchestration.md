---
name: task-orchestration
group: project-workflow-automation
description: "Design dependency-aware task execution with DAGs, ordering, retries, timeouts, concurrency limits and failure handling. Pick it to schedule and coordinate multi-step jobs or pipelines."
keywords_th: ["จัดลำดับงาน", "ควบคุมลำดับการรันงาน", "ความสัมพันธ์ระหว่างงาน", "รันงานซ้ำเมื่อล้มเหลว", "งานแบบขนาน", "ตารางรันงานอัตโนมัติ"]
keywords_en: ["DAG", "task dependencies", "topological sort", "retry backoff", "idempotent tasks", "dead letter queue", "scheduler"]
related: ["agent-orchestrator", "workflow-automation", "dependency-tracking", "multi-agent-coordination"]
---
# task-orchestration

## When to use
- Chaining extract, transform and load jobs where some steps may run in parallel.
- Defining retry, timeout and failure behavior for a multi-step nightly batch.
- Sequencing human and automated tasks with dependencies in one flow.

## When NOT to use
- Coordinating several LLM agents with roles and handoffs: use `multi-agent-coordination`.
- Only tracking project dependencies for a schedule: use `dependency-tracking`.

## Procedure
1. List tasks with inputs, outputs, owner, expected duration and side effects.
2. Model dependencies as a directed acyclic graph; run cycle detection and fix any cycle.
3. Compute a topological order and the critical path (longest duration path); identify tasks that can run in parallel.
4. Make each task idempotent or add a de-duplication key so reruns are safe.
5. Set per-task timeout, retry count with exponential backoff and jitter, and which errors are retryable versus fatal.
6. Set concurrency limits per resource (database connections, API rate limits) and priorities.
7. Define failure policy: stop downstream, skip, or continue; route exhausted retries to a dead-letter queue or human task with alert.
8. Add run-level state (run ID, task status, start/end, attempt), and test with injected failures and a partial rerun from the failed task.

## Output
Dependency graph, task table (timeout, retries, concurrency, failure policy), critical-path estimate, and failure-injection test results.

## Verify
- Graph has no cycles and no task starts before all its upstream tasks succeed.
- Rerunning a completed or half-completed run causes no duplicate side effects.
- A forced failure produces the documented downstream behavior and an alert.
