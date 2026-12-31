---
name: workflow-automation
group: project-workflow-automation
description: "Implement an approved workflow as an automated flow with triggers, retries, error handling, audit logging and monitoring. Use when a designed process must run without manual hand-offs."
keywords_th: ["ทำเวิร์กโฟลว์อัตโนมัติ", "ตั้ง trigger", "ลดงานมือ", "จัดการ error ของ flow", "ลองใหม่อัตโนมัติ", "แจ้งเตือนเมื่อ flow พัง", "เชื่อมระบบ"]
keywords_en: ["trigger webhook schedule", "idempotency key", "retry backoff", "dead letter queue", "n8n Power Automate", "automation runbook"]
related: ["workflow-design", "rpa-automation", "automation-monitoring", "task-orchestration"]
---
# workflow-automation

## When to use
- An approved workflow design needs to be built in an automation platform.
- A repetitive hand-off (copy data, send reminder, create ticket) should run on a trigger or schedule.
- An existing automation fails silently and needs retries, alerts and logging.

## When NOT to use
- The process itself is not yet agreed: use `workflow-design`.
- Automating a desktop UI with no API: use `rpa-automation`.

## Procedure
1. Confirm the target platform and the connectors available; confirm access rather than assuming it, and request least-privilege service accounts.
2. Map each design step to a trigger (webhook, schedule, event) or an action, and list the systems and APIs touched with their rate limits.
3. Make each action idempotent: use a unique key per request so a retry or duplicate trigger cannot create double records.
4. Add error handling: retry transient failures with exponential backoff and a cap, route permanent failures to a dead-letter queue or error list, and notify an owner.
5. Keep secrets in the platform's secret store, never in flow definitions or logs; mask personal data in logs.
6. Add approval steps with timeouts and escalation exactly as designed, and record who approved and when.
7. Test in a non-production environment with the design's exception cases, including duplicate trigger, API timeout and invalid payload; use a dry-run mode for any write action.
8. Set monitoring: success rate, run duration, queue depth and an alert threshold; write a runbook for restart and rollback.

## Output
A working flow definition, a test report per scenario, a runbook (owner, alerts, restart, rollback) and a log schema for audit.

## Verify
- Replaying the same trigger twice produces one result.
- A forced failure reaches the dead-letter list and the owner alert.
- No credential or personal data appears in flow exports or run logs.
