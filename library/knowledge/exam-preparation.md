---
name: exam-preparation
group: education-training
description: "Builds a dated revision plan from exam format and syllabus weights, with timed past-paper practice, error log and spaced review. Pick it when a specific exam date is fixed."
keywords_th: ["เตรียมสอบ", "แผนอ่านหนังสือสอบ", "ตารางทบทวน", "ฝึกทำข้อสอบเก่า", "จับเวลาทำข้อสอบ", "สอบเข้า", "สรุปก่อนสอบ"]
keywords_en: ["exam revision plan", "past paper practice", "spaced repetition", "mock exam", "error log", "study schedule", "time per mark"]
related: ["personalized-tutoring", "quiz-generation", "learning-path", "learning-assessment"]
---
# exam-preparation

## When to use
- A student has 8 weeks before a national or entrance exam and needs a topic schedule.
- A candidate keeps running out of time and needs timed-section drills.
- A tutor wants a mock-exam cycle with score tracking and weak-topic follow-up.

## When NOT to use
- Writing the questions themselves: use `quiz-generation`.
- Teaching a topic from scratch to one learner: use `personalized-tutoring`.

## Procedure
1. Confirm exam name, date, format (sections, marks, duration, negative marking), allowed materials, and the official syllabus; do not assume weights, ask for the official blueprint.
2. Count days remaining and usable study hours per week.
3. Self-rate each syllabus topic (red/amber/green) from a baseline timed paper, and weight priority = exam weight x weakness.
4. Allocate hours backward from the exam date; reserve the final week for mixed review and the last two days for light recall.
5. Schedule spaced reviews at expanding gaps (for example 1, 3, 7, 14 days) for each topic.
6. Plan timed practice and compute time per mark = duration / total marks; set per-section time limits.
7. After each paper, log every lost mark in an error log: topic, cause (knowledge, method, misread, time), fix.
8. Re-rank topics weekly from the error log.

## Output
Day-by-day calendar, topic priority table, timed-practice schedule, error-log template, and a mock-score tracker.

## Verify
- Hours allocated total no more than the available hours and every syllabus topic appears at least once.
- Format details (marks, duration, penalties) match the official source supplied.
- Each weekly re-plan cites error-log evidence, not guesses.
