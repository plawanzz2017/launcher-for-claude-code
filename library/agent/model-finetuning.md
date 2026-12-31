---
name: model-finetuning
group: ai-ml-agent-engineering
description: "Plan and run fine-tuning of LLMs or classifiers (SFT, LoRA/QLoRA, preference tuning): data format, hyperparameters, baselines, regression evals. Use when prompting and RAG are not enough."
keywords_th: ["ฟายจูนโมเดล", "ปรับแต่งโมเดล", "LoRA", "เทรนโมเดลเพิ่ม", "SFT", "ข้อมูลฝึกสอน", "ปรับโมเดลให้เข้ากับงาน"]
keywords_en: ["fine-tune LLM", "LoRA QLoRA", "supervised fine-tuning", "DPO preference tuning", "catastrophic forgetting", "train eval split", "adapter"]
related: ["dataset-curation", "synthetic-data-generation", "model-evaluation", "model-selection"]
---
# model-finetuning

## When to use
- Prompting and retrieval plateau below the quality bar on a stable, well-defined task.
- Need a smaller, cheaper model to match a larger one on a narrow task (distillation via SFT).
- Enforcing consistent style, format or domain terminology at scale.

## When NOT to use
- Building or cleaning the training data itself: use `dataset-curation`.
- Only measuring model quality with no training: use `model-evaluation`.

## Procedure
1. Establish baselines first: best prompt, few-shot, and RAG results on the eval set; fine-tune only if the gap justifies it.
2. Confirm the provider or framework supports the chosen base model and license permits fine-tuning and your use.
3. Prepare data in the required format (e.g. chat-message JSONL), deduplicate, and split train/validation/test by group so no near-duplicates leak across splits.
4. Choose the method: hosted fine-tuning API, full fine-tune, or LoRA/QLoRA with rank, alpha and target modules; start with small learning rate and 1-3 epochs.
5. Track train and validation loss each epoch; stop on validation divergence (overfitting) and keep checkpoints.
6. Evaluate on the untouched test set against the baseline, plus a general-capability regression set to detect catastrophic forgetting and safety regressions.
7. Run error analysis by category; fix data, not hyperparameters, when errors are systematic.
8. Record seed, data hash, config and cost; version the adapter/model and define a rollback.

## Output
Training config, versioned dataset manifest, loss curves, comparison table versus baselines, and a go/no-go note.

## Verify
- Test data was never seen in training, including paraphrased duplicates.
- Gain over the best prompt baseline exceeds run-to-run variance.
- Regression suite shows no unacceptable drop on general or safety behavior.
