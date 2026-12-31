---
name: hallucination-checking
group: ai-governance-enterprise-security
description: "Measure and gate fabricated or unsupported claims in LLM outputs with a golden set, claim-level labeling and thresholds. Pick it before rollout or after users report invented facts."
keywords_th: ["ตรวจจับ hallucination", "AI แต่งข้อมูลเอง", "ตอบมั่ว", "วัดความแม่นยำ LLM", "ชุดทดสอบคำตอบ AI", "อ้างอิงปลอม", "ประเมินความน่าเชื่อถือ AI"]
keywords_en: ["fabrication rate", "unsupported claims", "faithfulness evaluation", "golden set", "LLM judge calibration", "false premise prompts", "abstention rate"]
related: ["source-grounding", "fact-checking", "llm-evaluation", "source-verification"]
---
# hallucination-checking

## When to use
- Measuring the fabrication rate of an internal assistant before enterprise rollout.
- Auditing a RAG answer set after users reported invented policy clauses or citations.
- Setting a release threshold for a model, prompt or retrieval change.

## When NOT to use
- Building citation enforcement in the pipeline: use `source-grounding`.
- Verifying one human-written claim: use `fact-checking`.

## Procedure
1. Define the claim unit (one atomic assertion) and risk tiers, for example legal, financial, medical, general. Name an owner per tier.
2. Build a golden set stratified by tier. Include unanswerable questions and false-premise questions. Record the reference source for each item.
3. Pin model version, temperature, system prompt and retrieval config. Run every prompt at least 3 times to expose variance.
4. Split outputs into atomic claims. Label each supported, contradicted or unverifiable against the source. Humans label a sample; calibrate any LLM judge against them with Cohen's kappa.
5. Compute unsupported-claim rate = (contradicted + unverifiable) / total claims, per tier, with a Wilson 95% interval. Also compute abstention rate on unanswerable items.
6. Validate every citation, URL, case number, API name or figure by direct lookup. Count dead or invented ones separately.
7. Set pass thresholds per tier and map failures to controls: forced abstention, mandatory human review, blocked use case.
8. Store prompts, outputs, labels and run IDs as the audit trail.

## Output
Assessment report with a metrics table per tier, failed-case appendix, recommended controls with owners, and the versioned evidence files.

## Verify
- Judge-versus-human kappa is reported and acceptable on a held-out sample.
- Repeat runs give a rate inside the stated interval; if not, the set or settings are unstable.
- A manual spot check of items labeled supported finds no unsupported claim.
