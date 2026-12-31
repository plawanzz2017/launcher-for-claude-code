---
name: automation-monitoring
group: project-workflow-automation
description: "Set up monitoring, alerting and failure handling for workflow automations: run status, SLAs, retries, dead letters and owners. Use when automated flows must be observable and recoverable."
keywords_th: ["มอนิเตอร์ระบบอัตโนมัติ", "แจ้งเตือนเมื่อ workflow ล้มเหลว", "ตรวจสอบงานอัตโนมัติ", "ดู log การรันงาน", "retry งานที่พัง", "SLA ของ automation", "แดชบอร์ดสถานะงาน"]
keywords_en: ["workflow monitoring", "alert rules", "retry policy", "dead letter queue", "run history", "SLA breach", "idempotency"]
related: ["workflow-automation", "rpa-automation", "infrastructure-monitoring", "audit-logging"]
---
# automation-monitoring

## When to use
- A scheduled or event-driven workflow fails silently and nobody notices for days.
- A new automation goes live and needs alert thresholds and an owner on call.
- Duplicate or missing runs are suspected and run history must be audited.

## When NOT to use
- Designing or building the flow itself: use `workflow-automation`.
- Server, CPU and network health monitoring: use `infrastructure-monitoring`.

## Procedure
1. Inventory each automation: trigger, schedule, inputs, downstream systems, business owner, and expected run duration.
2. Define signals per flow: run success/failure count, duration, queue depth or backlog age, records processed vs expected, and last-success timestamp.
3. Set thresholds from observed history, not guesses: for example alert if no success within 1.5x the schedule interval, or duration above p95 plus margin.
4. Specify failure handling: retries with exponential backoff and a cap, then route to a dead-letter queue or manual-review list; confirm the step is idempotent so a retry cannot double-post.
5. Map each alert to severity, recipient and response time; avoid paging for self-healed retries.
6. Capture correlation IDs in logs so one record can be traced across steps, and keep sensitive data out of logs.
7. Test with injected faults: bad payload, timeout, expired credential, downstream outage, and verify the alert fires.
8. Write a short runbook per flow: symptoms, checks, safe restart, escalation.

## Output
A monitoring spec: per-flow table of signals, thresholds, severity, recipient and runbook link, plus the retry/dead-letter design and the fault-injection test results.

## Verify
- Every injected fault produced exactly one alert reaching the named owner.
- Re-running a failed item does not create duplicate downstream records.
- A silent stop (no runs at all) is detected by the last-success check.
