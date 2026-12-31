---
name: classification-model
group: ai-ml-agent-engineering
description: "Build and evaluate classifiers (text, tabular, LLM-based): features, class imbalance, thresholds, precision/recall/F1, calibration and error analysis. Use when predicting categories from data."
keywords_th: ["โมเดลจำแนกประเภท", "classifier", "แยกหมวดหมู่", "precision recall", "ข้อมูลไม่สมดุล", "ปรับ threshold", "confusion matrix"]
keywords_en: ["classifier training", "confusion matrix", "F1 score", "ROC AUC PR curve", "class imbalance", "threshold tuning", "calibration"]
related: ["dataset-curation", "model-evaluation", "document-classifier", "anomaly-detection"]
---
# classification-model

## When to use
- Predicting labels such as ticket category, spam, intent or churn-risk class.
- Positive class is rare and accuracy looks high but misses real cases.
- Choosing between a classic model (logistic regression, gradient boosting) and an LLM classifier.

## When NOT to use
- Classifying uploaded documents by type specifically: use `document-classifier`.
- Finding unlabeled outliers: use `anomaly-detection`.

## Procedure
1. Define classes, the cost of each error type (false positive vs false negative) and the metric that reflects it.
2. Inspect label distribution and leakage: drop features derived from the target or from future information.
3. Split stratified, grouped by entity or time when data is temporal; keep a final test set untouched.
4. Build a trivial baseline (majority class, keyword rules) then a simple model (TF-IDF plus logistic regression, or gradient boosting); try an LLM few-shot classifier if labels are few.
5. Handle imbalance with class weights, resampling inside cross-validation folds only, or threshold moves; avoid oversampling before splitting.
6. Report per-class precision, recall, F1 = 2PR/(P+R), macro and weighted averages, PR-AUC for rare classes, and the confusion matrix with confidence intervals via bootstrap.
7. Tune the decision threshold on validation to meet the cost target; check calibration (reliability curve, Brier score).
8. Do error analysis on top confusions and slice by subgroup; define monitoring for label drift.

## Output
Trained model artifact, metrics report (per-class table, confusion matrix, chosen threshold), error analysis notes and the reproducible training script with seed.

## Verify
- Metrics come from data unseen during tuning and no leakage features remain.
- Result beats the trivial baseline by more than bootstrap interval width.
- Minority-class recall is reported explicitly, not hidden by overall accuracy.
