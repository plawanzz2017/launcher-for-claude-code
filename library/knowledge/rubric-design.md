---
name: rubric-design
group: education-training
description: "Creates analytic or holistic scoring rubrics with weighted criteria, observable level descriptors, anchors and an inter-rater check. Pick it for grading essays, projects or presentations."
keywords_th: ["เกณฑ์การให้คะแนน", "รูบริก", "ประเมินชิ้นงาน", "ระดับคุณภาพ", "เกณฑ์ประเมินโครงงาน", "ตรวจให้คะแนนสม่ำเสมอ", "สกอร์รูบริก"]
keywords_en: ["scoring rubric", "analytic rubric", "performance criteria", "level descriptors", "inter-rater reliability", "Cohen kappa", "anchor samples"]
related: ["learning-assessment", "educational-feedback", "quiz-generation", "stem-project-design"]
---
# rubric-design

## When to use
- Grade a 1,000-word essay or capstone report consistently across several markers.
- Evaluate a group presentation or lab project against stated objectives.
- Turn vague criteria such as "good work" into observable level descriptions.

## When NOT to use
- Auto-gradable right/wrong items: use `quiz-generation`.
- Deciding the overall assessment strategy and weights across a course: use `learning-assessment`.

## Procedure
1. Confirm the task, learner level, the objectives being assessed, and whether scoring is analytic (per criterion) or holistic (single judgement).
2. Derive 3-6 criteria directly from the objectives; drop criteria that measure effort or neatness unless stated as objectives.
3. Choose 3-5 performance levels with labels and point values.
4. Write each descriptor as observable evidence, differing between adjacent levels by one clear feature; avoid relative words like "good" or "some".
5. Weight criteria so total points = 100 (or the required scale) and show the conversion to grade bands.
6. Select or write 2-3 anchor samples per level and score them by each marker independently.
7. Compute agreement: percent exact agreement and Cohen's kappa (weighted kappa for ordered levels); revise descriptors where markers diverge by more than one level.
8. Add a moderation step for borderline totals.

## Output
Rubric table (criteria x levels with descriptors and points), weighting and grade conversion, marker guidance with anchor samples, and an agreement log.

## Verify
- Weights and level points sum correctly to the stated total.
- No two adjacent descriptors overlap or leave a gap, and each maps to an objective.
- Independent markers scoring the anchors reach the agreed kappa threshold set with the user.
