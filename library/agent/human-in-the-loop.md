---
name: human-in-the-loop
group: ai-ml-agent-engineering
description: "Design human review for AI workflows: confidence thresholds, sampling, review queues, SLAs, escalation and reviewer agreement metrics. Use when deciding what a person must check before AI output takes effect."
keywords_th: ["คนตรวจสอบร่วมกับ AI", "คิวตรวจทานงาน", "เกณฑ์ความมั่นใจ", "ส่งต่อให้คนอนุมัติ", "สุ่มตรวจผลลัพธ์", "ผู้ตรวจสอบมนุษย์"]
keywords_en: ["human review", "review queue", "confidence threshold", "escalation", "inter-annotator agreement", "Cohen's kappa", "automation rate", "active learning"]
related: ["human-approval-gate", "approval-workflow", "agent-evaluation", "agent-orchestrator"]
---
# human-in-the-loop

## When to use
- Deciding which AI outputs auto-approve, which go to a reviewer, and which are blocked.
- Setting up a labeling or correction queue whose edits feed model improvement.
- Reviewers are overloaded or rubber-stamping and you need to rebalance sampling.

## When NOT to use
- Gating a single irreversible agent action with an approver: use `human-approval-gate`.
- Routing business approvals by amount or role: use `approval-matrix`.

## Procedure
1. Define the decision unit, cost of a wrong auto-approval versus a needless review, and the target error rate after review.
2. Obtain calibrated confidence: check a reliability curve or expected calibration error on labeled data before trusting any threshold.
3. Set three zones: auto-accept, review, reject or escalate. Pick thresholds from a precision-versus-coverage curve on held-out data, not by feel.
4. Keep a random audit sample of auto-accepted items (for example a few percent; choose from risk) to estimate the true error rate with a confidence interval.
5. Design the review interface: show the evidence and the model suggestion, capture accept, edit or reject plus a reason code, and hide the confidence score if it causes anchoring.
6. Measure reviewer reliability: double-review a subset and compute Cohen's kappa; resolve disagreements by a senior reviewer and refine the guidelines.
7. Set queue SLAs, priority by risk and age, escalation paths, and workload caps to limit fatigue.
8. Feed corrections into the evaluation set or retraining data and recompute thresholds regularly.

## Output
A human-review design: zone thresholds with supporting curves, sampling plan, reviewer guideline and reason codes, SLA and escalation rules, and a metrics dashboard spec (automation rate, post-review error, review time, kappa).

## Verify
- Audit-sample error on auto-accepted items stays under the agreed limit, with the interval shown.
- Kappa on double-reviewed items meets the target stated in the guideline.
- Items beyond the SLA are escalated automatically in a test run.
