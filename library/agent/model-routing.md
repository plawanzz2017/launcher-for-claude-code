---
name: model-routing
group: ai-ml-agent-engineering
description: "Design runtime routing of requests across models (cheap vs strong, fallback, specialized) using classifiers or rules, with cost/quality evals. Use when one model for all traffic wastes cost or quality."
keywords_th: ["เราต์โมเดล", "สลับโมเดลอัตโนมัติ", "ลดต้นทุน LLM", "โมเดลสำรอง", "แยกคำขอไปโมเดล", "fallback โมเดล", "ตัวจัดเส้นทางโมเดล"]
keywords_en: ["LLM router", "cascade", "fallback model", "cost-aware routing", "difficulty classifier", "model gateway", "escalation"]
related: ["model-selection", "tool-router", "ai-cost-monitoring", "classification-model"]
---
# model-routing

## When to use
- Traffic mixes easy and hard requests and a single strong model is too costly.
- Need automatic fallback when a provider errors, rate-limits or times out.
- Certain request types (code, vision, long context) need specialized models.

## When NOT to use
- Choosing one model for a fixed workload: use `model-selection`.
- Routing among tools rather than models: use `tool-router`.

## Procedure
1. Sample real traffic and label request categories and difficulty; estimate the share of each.
2. Pick the routing strategy: rules (length, language, keywords, modality), a trained or LLM-based difficulty classifier, or cascade (try cheap, escalate on low confidence or failed validation).
3. Define the escalation signal: schema validation failure, self-reported confidence, verifier check or classifier score; avoid trusting raw model confidence without calibration.
4. Evaluate on a labeled set: for each route compute quality, cost and latency; compute blended cost = sum(share_i x cost_i) plus the router's own cost.
5. Tune the threshold on a validation split and plot the quality-vs-cost curve; choose the operating point meeting the quality floor.
6. Implement fallbacks with timeouts, retry with backoff, circuit breaker and a final default model; keep prompts compatible across routes.
7. Log route chosen, reason, tokens, latency and outcome for every request; shadow-test changes before enabling.
8. Monitor misroutes and drift weekly; re-label a sample.

## Output
Routing spec (rules or classifier), threshold choice with the cost-quality curve, fallback policy, and logging schema.

## Verify
- Blended quality on a held-out set meets the floor, not only on tuning data.
- Forced provider failure triggers fallback within the timeout.
- Router overhead (latency and cost) is included in totals.
