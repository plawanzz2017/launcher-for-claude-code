---
name: rpa-automation
group: project-workflow-automation
description: "Assess and design robotic process automation for repetitive rule-based UI or file tasks, with exception handling, queues, vaulted credentials and ROI. Pick it for bot design, not API integration."
keywords_th: ["ทำงานซ้ำอัตโนมัติ", "บอทอัตโนมัติ", "rpa", "ลดงานคีย์ข้อมูล", "ประเมินความคุ้มค่าระบบอัตโนมัติ", "บอทกรอกฟอร์ม"]
keywords_en: ["robotic process automation", "bot design", "process definition document", "work queue", "selectors", "exception handling", "automation ROI"]
related: ["browser-automation", "workflow-automation", "automation-monitoring", "spreadsheet-automation"]
---
# rpa-automation

## When to use
- Deciding whether a repetitive data-entry process is suitable for a bot.
- Designing a bot that moves data between a legacy desktop app and a spreadsheet.
- Adding retries, queues and exception handling to a flaky bot.

## When NOT to use
- A stable API exists and the flow is system-to-system: use `workflow-automation`.
- Only browser scripting is needed: use `browser-automation`.

## Procedure
1. Score suitability: rule-based, structured digital input, stable UI, sufficient volume, low exception rate; reject judgment-heavy steps.
2. Write a process definition document: step-by-step actions, screens, data fields, business rules, and exception list.
3. Estimate ROI: annual saving = volume x minutes per item x loaded hourly cost / 60, minus build, license and maintenance; state inputs as assumptions.
4. Design as queue-based transactions: one item per transaction, idempotent, with item status (New, In Progress, Success, Business Exception, System Exception).
5. Separate business exceptions (no retry, route to human) from system exceptions (retry with limit, then screenshot and stop).
6. Plan credentials in a secrets vault or orchestrator asset; never hardcode them in the workflow or logs.
7. Prefer stable selectors or attributes over coordinates; add waits on element state, not fixed sleeps.
8. Test on a non-production environment with edge data, then run a monitored pilot with a rollback plan.

## Output
Suitability scorecard, process definition document, bot flow with exception matrix, ROI calculation, and monitoring and rollback plan.

## Verify
- Rerunning a transaction does not create duplicate records.
- Every exception type has a defined action and owner.
- No credential or personal data appears in code, logs or screenshots.
