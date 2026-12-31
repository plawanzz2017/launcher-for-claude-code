---
name: ai-cost-monitoring
group: ai-governance-enterprise-security
description: "Track and cap LLM spend by tokens, model, team and feature with budgets, alerts and anomaly checks. Pick it when AI bills rise unexpectedly or chargeback is required."
keywords_th: ["ติดตามค่าใช้จ่าย AI", "ค่า token", "งบประมาณ LLM", "แจ้งเตือนค่าใช้จ่ายพุ่ง", "แบ่งต้นทุนตามทีม", "จำกัดการใช้ API", "ค่าใช้จ่ายต่อคำขอ"]
keywords_en: ["token usage", "cost per request", "budget alerts", "chargeback tagging", "rate limit quota", "prompt caching savings", "runaway agent loop"]
related: ["ai-observability", "model-routing", "anomaly-detection", "budget-control"]
---
# ai-cost-monitoring

## When to use
- The monthly AI bill jumped and nobody can say which team, feature or key caused it.
- Finance needs per-department chargeback for model usage.
- An agent loop or oversized context could burn budget unattended and hard caps are needed.

## When NOT to use
- Choosing cheaper models per request type: use `model-routing`.
- General finance budget tracking outside AI usage: use `budget-control`.

## Procedure
1. Tag every call with team, application, environment, feature and user or service identity. Untagged spend is a finding.
2. Collect usage from provider billing exports and gateway logs: input tokens, output tokens, cached tokens, model ID, latency. Confirm current prices from the provider's price page rather than from memory.
3. Compute cost = input_tokens x input_price + output_tokens x output_price (adjust for cache rates where applicable). Reconcile the sum to the invoice and explain any gap.
4. Build views: cost per request, cost per successful task, top 10 consumers, share by model.
5. Set budgets with soft alerts (for example 50/80/100% of a monthly figure agreed with the owner) and hard per-key limits, plus max tokens and max iterations per agent run.
6. Detect anomalies with a rolling baseline (z-score or percent over trailing 7-day median) and test it with a synthetic spike.
7. Document the runbook: who is paged, how a key is disabled, how spend is forecast.

## Output
Cost dashboard definition, tagging standard, budget and alert table with owners, reconciliation note, and runbook.

## Verify
- Dashboard totals match the provider invoice within a stated tolerance.
- A simulated spike triggers an alert and the hard cap actually stops calls.
- Untagged spend share is reported and falling.
