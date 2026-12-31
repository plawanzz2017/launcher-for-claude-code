---
name: uat-signoff
group: code-skill
description: "Prepare and run User Acceptance Testing with business users: acceptance criteria, scripts in business language, defect triage and a recorded sign-off. Use after SIT passes and before the production release gate."
keywords_th: ["ทดสอบ UAT", "ผู้ใช้ทดสอบ", "ลงนามรับงาน", "ตรวจรับระบบ", "เกณฑ์ตรวจรับ"]
keywords_en: ["UAT", "user acceptance testing", "sign-off", "acceptance criteria", "business validation"]
related: ["release-validation", "usability-testing", "test-reporting", "requirements-traceability"]
---
# uat-signoff

## When to use
- SIT has passed and business users must confirm that the release does their real work.
- A UAT cycle needs scripts, a defect list and a sign-off record.
- Deciding with the business owner whether open issues block the release.

## When NOT to use
- Technical testing between systems: use `sit-execution`.

## Procedure
1. Name the business owner who can accept the release, and the users who will test it.
2. Trace each requirement to acceptance criteria that a user can observe. Mark any requirement with no criterion.
3. Write scripts in business language from real tasks: start state, steps, expected result, and space for evidence.
4. Prepare the UAT environment and approved data. Do not use production, and do not copy personal data without approval.
5. Confirm entry criteria: SIT result available, known defects listed, users trained on what changed.
6. Run with the users. Record who tested, when, the result and evidence; Claude must not mark a user's test as passed.
7. Triage each issue with the owner as defect, change request or training need, with severity and a decision.
8. Retest fixed defects with the user who found them.
9. Record the decision: accepted, accepted with listed conditions, or rejected. The named owner makes this decision.

## Output
Requirement trace, scripts with results, issue list with decisions, and the sign-off record naming the owner and date.

## Verify
Every requirement has a tested criterion or a recorded exception, every failed script has a decision, and the sign-off comes from the named owner.
