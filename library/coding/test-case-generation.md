---
name: test-case-generation
group: quality-assurance-testing
description: "Derives structured test cases from requirements using equivalence partitioning, boundary values, decision tables, state transitions and pairwise combinations. Use when coverage must be justified."
keywords_th: ["สร้าง test case", "เขียนกรณีทดสอบ", "ค่าขอบเขต", "ตารางตัดสินใจ", "กรณีทดสอบจาก requirement", "ออกแบบ test case"]
keywords_en: ["boundary value analysis", "equivalence partitioning", "decision table testing", "state transition testing", "pairwise testing", "negative test cases", "test design techniques"]
related: ["test-plan", "unit-testing", "api-testing", "requirements-traceability"]
defers_to: ["testplan"]
---
# test-case-generation

## When to use
- A requirement or user story needs a reviewable set of test cases with expected results.
- An input field or rule has ranges, so boundaries and invalid values must be covered.
- A feature has many option combinations and the case count must be reduced systematically.

## When NOT to use
- Planning schedule, scope and criteria: use `test-plan`.
- Writing runnable code-level tests for a function: use `unit-testing`.

## Procedure
1. Read each requirement and give it an ID; list ambiguities as questions rather than assuming behaviour.
2. Pick the technique per rule: equivalence partitioning for input classes, boundary value analysis (min-1, min, min+1, max-1, max, max+1), decision table for rule combinations, state transition for workflows, pairwise for many parameters.
3. Add negative and error cases: empty, null, wrong type, overlong, special characters, Thai and Unicode text, duplicate submission, permission denied.
4. Write each case with ID, requirement link, preconditions, test data, numbered steps and a specific expected result (exact value or message).
5. Mark priority by risk and whether the case is automatable.
6. Remove duplicates that exercise the same partition or path.
7. Build a requirement-to-case coverage table and show any gap.

## Output
A test case table (ID, requirement ID, precondition, data, steps, expected result, priority, automation flag) plus the coverage table and the open-question list.

## Verify
- Every boundary has cases on both sides of the limit.
- Each expected result is observable and exact, not "works correctly".
- Every requirement ID has at least one positive and one negative case.
