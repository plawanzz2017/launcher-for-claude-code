---
name: dataset-curation
group: ai-ml-agent-engineering
description: "Collect, clean, label, deduplicate and document datasets for ML and LLM evaluation or training: label guidelines, agreement, splits, bias and PII checks. Use before training or building eval sets."
keywords_th: ["เตรียมชุดข้อมูล", "คัดข้อมูลฝึกโมเดล", "ติดป้ายกำกับข้อมูล", "ลบข้อมูลซ้ำ", "แบ่งชุดข้อมูล", "ทำ eval set", "คุณภาพข้อมูลฝึก"]
keywords_en: ["data labeling", "annotation guidelines", "inter-annotator agreement", "deduplication", "train test split", "data card", "label noise"]
related: ["synthetic-data-generation", "model-finetuning", "pii-detection", "data-validation"]
---
# dataset-curation

## When to use
- Assembling a labeled set to fine-tune or to evaluate an LLM feature.
- An existing dataset has suspected label noise, duplicates or class imbalance.
- Preparing a dataset with documentation for audit or sharing.

## When NOT to use
- Generating artificial examples with a model: use `synthetic-data-generation`.
- Generic schema/range checks on business tables: use `data-validation`.

## Procedure
1. Define the task, label taxonomy and target distribution; confirm source rights, license and consent for each data source.
2. Write annotation guidelines with definitions, positive and negative examples and edge-case rules.
3. Pilot-label 100 items with 2+ annotators; compute Cohen's kappa (two raters) or Krippendorff's alpha; revise guidelines until agreement is acceptable for the task.
4. Remove exact duplicates by hash and near-duplicates by MinHash or embedding similarity; remove them before splitting.
5. Scan for PII and secrets and redact or drop; record what was removed.
6. Find label noise: review disagreements and high-loss samples from a cross-validated model.
7. Split train/val/test stratified by label and grouped by source/user/document to avoid leakage; freeze the test set.
8. Audit class balance and subgroup coverage; document in a data card (sources, collection dates, known biases, intended use, version hash).

## Output
Versioned dataset files with split manifest, annotation guideline, agreement report, and a data card.

## Verify
- No example or near-duplicate appears across splits.
- Agreement score meets the stated threshold and disagreements were adjudicated.
- Scan reports zero unredacted PII or credentials in the released files.
