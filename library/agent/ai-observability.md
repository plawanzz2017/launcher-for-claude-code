---
name: ai-observability
group: ai-ml-agent-engineering
description: "Instrument LLM apps and agents with traces, token/latency/cost metrics, online eval scores and drift alerts. Pick it when you must see why a model or agent run failed or regressed in production."
keywords_th: ["สังเกตการณ์ AI", "ติดตามเอเจนต์", "trace LLM", "ตรวจสอบต้นทุนโทเคน", "มอนิเตอร์โมเดล", "ดีบักเอเจนต์ใน production", "ความหน่วง LLM"]
keywords_en: ["LLM tracing", "OpenTelemetry GenAI", "token usage metrics", "p95 latency", "prompt versioning", "online evals", "drift detection", "span attributes"]
related: ["ai-cost-monitoring", "llm-evaluation", "agent-evaluation", "ai-incident-response"]
---
# ai-observability

## When to use
- An agent run gives a wrong answer in production and you need the full trace of prompts, tool calls and retries.
- Token spend or p95 latency per request rose after a prompt or model change and you cannot see where.
- You are designing logging for a new RAG or multi-step agent and must decide what to capture before launch.

## When NOT to use
- Offline benchmark design or scoring: use `llm-evaluation`.
- Pure spend budgeting and alert thresholds: use `ai-cost-monitoring`.

## Procedure
1. Define the unit of analysis: one trace per user request, one span per LLM call, tool call, retrieval and retry. Confirm the current OpenTelemetry GenAI semantic-convention attribute names before adopting them, as they have been evolving.
2. Attach to every span: model ID, prompt template version, input/output token counts, latency, finish reason, error class, and a request/session ID.
3. Compute cost per request as input_tokens x input_price + output_tokens x output_price, using prices read from config, never hard-coded.
4. Redact PII and secrets before export; decide full-payload versus hashed storage and the retention period.
5. Set sampling: keep 100% of errors and low-score traces, a small percentage of the rest.
6. Add online quality signals: user feedback, groundedness or format checks, tool-call failure rate; track p50/p95/p99 latency, not the mean.
7. Define alerts on rates over a window (error rate, cost per request, empty-retrieval rate) and compare against a pre-change baseline.
8. Document dashboards and a runbook linking each alert to a first diagnostic query.

## Output
An instrumentation spec (span schema, attribute table, redaction rules, sampling policy), a metrics and alert list with thresholds and owners, and a runbook.

## Verify
- Replay one known-bad request: its full trace is reconstructable from stored data alone.
- Summed per-request cost matches the provider invoice for the same period within a stated tolerance.
- A seeded PII string never appears in stored spans.
