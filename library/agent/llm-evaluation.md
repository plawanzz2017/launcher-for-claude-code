---
name: llm-evaluation
group: ai-ml-agent-engineering
description: "Design and run repeatable evaluations of LLM outputs: datasets, metrics, calibrated LLM judges, confidence intervals and regression gates. Pick it to compare prompts or models."
keywords_th: ["ประเมิน LLM", "วัดคุณภาพโมเดลภาษา", "ชุดทดสอบ prompt", "LLM เป็นผู้ตัดสิน", "เปรียบเทียบโมเดล", "ทดสอบถดถอย", "เกณฑ์ให้คะแนน"]
keywords_en: ["LLM eval harness", "LLM-as-judge", "golden dataset", "pass@k", "Cohen's kappa", "bootstrap confidence interval", "eval regression gate"]
related: ["agent-evaluation", "model-evaluation", "hallucination-checking", "benchmark-analysis"]
---
# llm-evaluation

## When to use
- Choosing between two prompts or models and you need a defensible, numbers-based answer.
- Setting up a regression gate so a prompt or model change cannot ship if quality drops.
- Building an LLM judge and needing to prove it agrees with human reviewers.

## When NOT to use
- Scoring multi-step tool-using agents on end-state success: use `agent-evaluation`.
- Evaluating a classical ML classifier with a confusion matrix: use `model-evaluation`.

## Procedure
1. Define the task, failure modes and a rubric with concrete score anchors; write down what counts as a pass.
2. Build the dataset from real inputs, stratified by difficulty and language (include Thai cases if used); split dev and held-out test, and check for contamination with training or few-shot examples.
3. Choose metrics by task: exact match or F1 for extraction, pass@k with unit tests for code, rubric scores for open text.
4. For an LLM judge, use a different model than the one under test, fixed rubric and temperature, randomized answer order, and measure agreement with human labels on a sample (Cohen's kappa).
5. Run each configuration at least 4 times with fixed settings; report mean, sd and n, never a single run.
6. Compare with paired tests or a bootstrap confidence interval; if the spread exceeds the effect, say so and stop tuning.
7. Store prompts, model IDs, seeds, outputs and scores so the run can be reproduced, and wire the gate into CI.

## Output
An eval suite (dataset, rubric, runner config) and a report with metrics table including mean, sd, n and intervals, judge agreement, and a ship or no-ship recommendation.

## Verify
- Judge agreement with humans meets the stated threshold before judge scores are trusted.
- Re-running the suite reproduces scores within the reported sd.
- No test item appears in the prompts, few-shot examples or dev set.
