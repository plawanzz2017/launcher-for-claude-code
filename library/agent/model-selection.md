---
name: model-selection
group: ai-ml-agent-engineering
description: "Choose an LLM or ML model for a task by comparing accuracy on your own eval set, latency, cost per task, context size and licensing. Use when picking or justifying a model before building."
keywords_th: ["เลือกโมเดล", "เปรียบเทียบโมเดล", "เลือก LLM", "โมเดลไหนดีที่สุด", "ต้นทุนต่อโมเดล", "ประเมินโมเดล", "เลือกขนาดโมเดล"]
keywords_en: ["choose LLM", "model comparison", "cost per task", "latency vs quality", "bake-off", "model shortlist", "build vs buy model"]
related: ["model-routing", "llm-evaluation", "benchmark-analysis", "ai-cost-monitoring"]
---
# model-selection

## When to use
- Starting a feature and deciding which hosted or open-weight model to use.
- A current model is too slow or expensive and you need a cheaper candidate that still passes quality.
- Justifying a model choice to stakeholders with data.

## When NOT to use
- Sending different requests to different models at runtime: use `model-routing`.
- Designing the metrics and graders themselves: use `llm-evaluation`.

## Procedure
1. Write the task definition and hard requirements: quality threshold, p95 latency, max cost per task, context length, modalities, data residency, license.
2. Build a representative eval set of 50+ real examples including edge cases, with labeled answers or a rubric; hold out part of it.
3. Shortlist 3-5 candidates across capability tiers, including the smallest model plausibly adequate; confirm current model names, prices and limits from official provider pages.
4. Run every candidate with the same prompt, same settings and temperature; repeat runs (n>=3) to capture variance.
5. Record accuracy, failure categories, tokens in/out, latency p50/p95 and compute cost per task = (input tokens x input price + output tokens x output price).
6. Test prompt sensitivity: rerun the top two with a revised prompt to see whether the gap is real.
7. Apply constraints as filters first, then rank by quality per cost; note the fallback model.
8. Define re-evaluation triggers: new model release, price change, quality drift.

## Output
Decision memo with comparison table (quality mean/sd, latency, cost per task), chosen model, fallback, assumptions and re-check triggers.

## Verify
- All candidates saw identical inputs and settings.
- Quality gaps exceed the run-to-run spread before declaring a winner.
- Cost per task uses measured token counts, not estimates.
