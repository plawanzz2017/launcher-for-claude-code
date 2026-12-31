---
name: learning-path
group: education-training
description: "Builds a sequenced learning path from a learner's current level to a target skill, with prerequisites, hours, resources and checkpoints. Use for self-study plans or staff upskilling roadmaps."
keywords_th: ["เส้นทางการเรียนรู้", "แผนการเรียนรู้รายบุคคล", "โรดแมปการเรียน", "วางแผนเรียนด้วยตัวเอง", "แผนพัฒนาทักษะ", "ลำดับหัวข้อที่ต้องเรียน", "แผนอัปสกิล"]
keywords_en: ["learning roadmap", "study plan", "upskilling plan", "prerequisite mapping", "skill progression", "self-paced curriculum"]
related: ["curriculum-design", "training-needs-analysis", "learning-assessment", "competency-framework"]
---
# learning-path

## When to use
- A beginner wants a 12-week plan to reach junior data analyst skills at 6 hours per week.
- An HR trainer needs an upskilling sequence for a team moving from Excel to Power BI.
- A student preparing for a standardized exam needs ordered topics with checkpoints.

## When NOT to use
- Designing a full course with lesson-level detail: use `curriculum-design`.
- Finding out which skills a team lacks: use `training-needs-analysis`.

## Procedure
1. Define the target outcome as observable tasks (for example, build and explain a pivot-based monthly report), plus deadline and weekly hours.
2. Establish the starting level with a short diagnostic: 5-10 questions or tasks per core topic; record the result per topic.
3. List required topics, then draw the prerequisite graph; order by topological sort so no topic appears before its prerequisite.
4. Estimate hours per topic and check total hours <= weekly hours x weeks; if over, cut or extend and say which.
5. Attach resources per topic and mark each as core or optional. Verify links and editions before listing; do not name resources whose existence is unconfirmed.
6. Insert a checkpoint after each module: a practice task with a pass criterion, and a review week every 3-4 weeks for spaced retrieval.
7. Add adjustment rules: if a checkpoint fails, repeat once, then add a bridging topic.

## Output
Week-by-week table (topic, prerequisite, hours, resource, checkpoint task, pass criterion) and a one-paragraph summary of assumptions.

## Verify
- No topic precedes its prerequisite.
- Total planned hours fit the available time.
- The final checkpoint matches the stated target outcome.

## Limits
Professional licensing paths must follow the awarding body's official requirements, which should be confirmed directly.
