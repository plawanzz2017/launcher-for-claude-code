---
name: usability-testing
group: web-development-ui-ux
description: "Plan, run and report moderated or remote usability tests on web screens with tasks, success metrics, severity ratings and fixes. Pick it to find where real users get stuck."
keywords_th: ["ทดสอบการใช้งาน", "ทดสอบผู้ใช้จริง", "สัมภาษณ์ผู้ใช้ทดลองหน้าจอ", "หาจุดที่ผู้ใช้ติด", "ประเมิน UX", "เขียนสคริปต์ทดสอบ", "คะแนน SUS", "รายงานผลทดสอบ"]
keywords_en: ["think-aloud", "task success rate", "SUS score", "severity rating", "moderated test", "five users", "time on task", "heuristic evaluation"]
related: ["ux-research", "accessibility-testing", "ui-testing", "conversion-optimization"]
---
# usability-testing

## When to use
- A prototype or live screen needs evidence on whether target users can complete key tasks.
- Before a redesign launch you need a prioritized list of usability problems.
- You must compare two flows on effort and errors with a small participant group.

## When NOT to use
- Automated regression checks of UI code: use `ui-testing`.
- Standards-based audit for assistive technology: use `accessibility-testing`.

## Procedure
1. Set the goals: two to four research questions, the target user profile and the screens or prototype version under test. Confirm what is in and out of scope.
2. Recruit 5 to 8 participants per distinct user group using a screener; plan more if you need quantitative comparison. Obtain written consent for recording and store recordings under the agreed retention rule.
3. Write realistic task scenarios without naming interface labels, with a clear success criterion and a time limit for each task.
4. Pilot the script with one colleague to fix ambiguous wording and recording problems.
5. Run sessions with think-aloud, a neutral moderator script, and no leading hints. Log task success (success, partial, fail), time on task, errors and quotes.
6. Collect post-task ease rating (SEQ) and a post-test SUS questionnaire; interpret SUS against the published average of about 68 as a benchmark only.
7. Rate each problem by frequency, impact and persistence; group by screen and by cause.
8. Recommend a specific change per top issue and name how a retest would confirm the fix.

## Output
- Test plan and script.
- Findings report: task metrics table, severity-ranked issues with evidence clips or quotes.
- Recommendation list with owners.

## Verify
- Every finding links to at least two participants or states a single-participant caveat.
- Success rates are reported with n and not as percentages alone.
- Task wording did not include on-screen labels that gave away the answer.
