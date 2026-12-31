---
name: synthetic-data-generation
group: ai-ml-agent-engineering
description: "Generate synthetic examples with LLMs or simulators for training, evaluation or testing: seed design, diversity, filtering, contamination and real-data validation. Use when real data is scarce or sensitive."
keywords_th: ["สร้างข้อมูลสังเคราะห์", "ข้อมูลจำลอง", "สร้างข้อมูลเทรนด้วย LLM", "เพิ่มข้อมูลน้อย", "ข้อมูลปลอมแทนข้อมูลจริง", "สร้างชุดทดสอบ", "augment ข้อมูล"]
keywords_en: ["synthetic data", "data augmentation", "self-instruct", "LLM-generated examples", "model collapse", "privacy-preserving data", "diversity sampling"]
related: ["dataset-curation", "model-finetuning", "llm-evaluation", "pii-redaction"]
---
# synthetic-data-generation

## When to use
- Too few real examples for a rare class, or real data cannot be used due to privacy.
- Need adversarial or edge-case prompts to extend an LLM eval set.
- Distilling a stronger model's outputs into training data for a smaller one, within license terms.

## When NOT to use
- Cleaning and labeling real data: use `dataset-curation`.
- Redacting identifiers in existing records: use `pii-redaction`.

## Procedure
1. State the purpose (train, eval, test fixtures) and the gap in real data; check the generator model's terms permit using outputs for training.
2. Build seed taxonomy: dimensions such as intent, difficulty, language, persona and format; sample combinations systematically rather than free-form prompting.
3. Generate with varied temperature and prompts; include negatives and boundary cases, and record generator, prompt and seed per row.
4. Filter: schema validation, dedup (embedding cosine threshold), length and language checks, and a verifier or second-model judge for correctness; spot-check 5% manually.
5. Measure diversity (distinct-n, embedding spread) and class balance against the target.
6. Prevent contamination: ensure synthetic items do not duplicate public benchmarks or the frozen real test set.
7. Validate utility: train or tune on synthetic plus real, test only on real held-out data; compare against real-only baseline.
8. Label every row as synthetic and keep it separate from real eval data; limit repeated generation from model outputs to avoid collapse.

## Output
Synthetic dataset with provenance columns, generation config, filter statistics, diversity report and real-data utility results.

## Verify
- Real held-out test performance improves or is unharmed versus real-only.
- No synthetic row leaks into the evaluation set.
- Manual sample finds error rate within the declared tolerance.
