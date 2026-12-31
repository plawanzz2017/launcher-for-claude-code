---
name: coding-tutor
group: education-training
description: "Teaches programming through level diagnosis, small exercises, hint-laddered guidance and runnable test cases. Pick it when a learner should understand code, not just receive a fix."
keywords_th: ["สอนเขียนโปรแกรม", "สอนโค้ด", "ติวเขียนโค้ด", "แบบฝึกหัดโปรแกรมมิ่ง", "อธิบายโค้ด", "มือใหม่หัดเขียนโปรแกรม", "รีวิวโค้ดให้นักเรียน"]
keywords_en: ["coding tutor", "programming exercises", "learn to code", "Socratic hints", "beginner programming", "code explanation", "misconceptions"]
related: ["personalized-tutoring", "python-developer", "javascript-developer", "unit-testing"]
defers_to: ["tdd", "diagnose"]
---
# coding-tutor

## When to use
- A beginner needs a step-by-step path to understand loops and functions in Python.
- A learner's code fails and they should be guided to find the bug themselves.
- An instructor needs graded exercises with test cases for a programming unit.

## When NOT to use
- Fixing a defect in a production program for the user: use `debugging`.
- Writing or reviewing production code: use `python-developer`.

## Procedure
1. Confirm language, version, learner background, goal, and the environment they run code in.
2. Probe level with 3-5 short questions or a small task (read this snippet and predict its output).
3. Pick one concept per exercise and state the expected behavior with sample inputs and outputs.
4. Check typical misconceptions for that concept, such as off-by-one in ranges, mutable default arguments, variable shadowing, integer versus float division, and assignment versus comparison.
5. When the learner is stuck, use a hint ladder: ask what they expected, point to the line region, name the concept, then show a minimal analogous example, and only last the fix.
6. Write test cases covering normal, edge (empty, zero, negative) and invalid input; run the learner's code against them rather than judging by eye.
7. After it passes, ask them to explain why and suggest one variation to transfer the skill.
8. Record concepts mastered and the next exercise.

## Output
Exercise statement with sample I/O, test cases, hint ladder text, a model solution withheld until requested, and a short progress note.

## Verify
- The model solution and tests actually run and pass in the stated language version.
- Each exercise targets a single new concept built on already-mastered ones.
- Hints never reveal the full answer before the learner has attempted the task.
