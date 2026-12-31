---
name: ux-research
group: web-development-ui-ux
description: "Plan and analyze user research: interviews, surveys, task-based tests, personas, journey maps. Pick it to find user needs and usability problems before or after designing a web product."
keywords_th: ["วิจัยผู้ใช้", "สัมภาษณ์ผู้ใช้", "ทดสอบการใช้งาน", "user journey", "persona", "แบบสอบถามผู้ใช้", "ปัญหาการใช้งาน", "วิเคราะห์พฤติกรรมผู้ใช้"]
keywords_en: ["user interviews", "journey map", "usability findings", "affinity mapping", "research plan", "SUS score", "jobs to be done", "persona"]
related: ["usability-testing", "customer-persona", "interview-synthesis", "survey-analysis"]
---
# ux-research

## When to use
- A team must decide what to build and needs evidence on user goals and pain points.
- Analytics show drop-off in a flow and the cause is unknown.
- Interview notes need synthesis into themes, personas and a journey map.

## When NOT to use
- Running moderated task tests on a built prototype: use `usability-testing`.
- Pure survey statistics: use `survey-analysis`.

## Procedure
1. State research questions and decisions they will inform; avoid vague goals like "learn about users".
2. Choose method per question: interviews (why), survey (how many), task test (can they), analytics (where).
3. Define screener criteria and sample; 5 participants per distinct segment finds most major issues, more for quantitative claims.
4. Write a neutral discussion guide: open questions, no leading wording, tasks phrased as scenarios.
5. Obtain consent and avoid collecting unnecessary personal data; anonymize recordings and notes.
6. Code notes into atomic observations, then affinity-map into themes; count participants per theme.
7. Rate issues by severity (frequency x impact) and, if a SUS questionnaire was used, compute the score (odd items minus 1, even items 5 minus value, sum x 2.5).
8. Convert themes into personas or journey stages with evidence links.

## Output
Research report: questions, method and sample, themes with participant counts and quotes, severity-ranked findings, persona/journey artifacts, and recommended actions.

## Verify
- Each finding cites at least the number of participants who showed it.
- Questions in the guide contain no leading wording.
- Recommendations trace to a stated research question.
