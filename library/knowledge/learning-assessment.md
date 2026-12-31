---
name: learning-assessment
group: education-training
description: "Designs an assessment strategy aligning objectives, formative and summative evidence, scoring, reliability and score interpretation. Pick it to judge whether learning happened."
keywords_th: ["ประเมินผลการเรียนรู้", "วัดผลประเมินผล", "ประเมินระหว่างเรียน", "ประเมินสรุปผล", "ความเที่ยงของข้อสอบ", "เกณฑ์ผ่าน", "วิเคราะห์ผลสอบ"]
keywords_en: ["learning assessment", "formative summative", "test reliability", "KR-20", "standard setting Angoff", "validity alignment", "score interpretation"]
related: ["quiz-generation", "rubric-design", "educational-feedback", "training-needs-analysis"]
---
# learning-assessment

## When to use
- Plan how a semester course will be assessed, with weights and evidence per objective.
- Analyze results of a finished test to decide who passed and which objectives failed.
- Set a defensible pass mark for a certification or training course.

## When NOT to use
- Writing individual test items: use `quiz-generation`.
- Scoring guides for essays, projects or presentations: use `rubric-design`.

## Procedure
1. Confirm purpose (diagnostic, formative, summative, certification), learner group, objectives, and constraints on time and marking effort.
2. Build an alignment matrix: objective x assessment method x weight; every objective needs evidence and every assessment needs an objective.
3. Choose methods fit for the verb (recall: test; perform: observation checklist; create: project with rubric).
4. Define the pass standard: criterion-referenced; for a cut score use a modified Angoff panel and record the judges' ratings and agreement.
5. After administration compute per-item p and discrimination, then internal consistency (KR-20 for right/wrong items, Cronbach's alpha otherwise).
6. Compute SEM = SD x sqrt(1 - reliability) and treat scores within about one SEM of the cut as uncertain.
7. Report by objective, not only total, and flag unfair or flawed items for review.
8. State limits: sample size, missing data, accommodations applied.

## Output
Alignment matrix, assessment schedule with weights, cut-score documentation, and an analysis report with per-objective results and recommended actions.

## Verify
- Weights sum to 100% and no objective is unassessed.
- Reliability and SEM recomputed from raw scores match the report.
- Flagged items are excluded or re-keyed consistently before final grades.
