---
name: infrastructure-monitoring
group: cybersecurity-it-infrastructure
description: "Design or review monitoring and alerting for servers, network and services: metrics, thresholds, alert routing and dashboards. Use when alerts are noisy, blind spots exist, or a stack is new."
keywords_th: ["ระบบมอนิเตอร์", "แจ้งเตือนเซิร์ฟเวอร์", "ตรวจสอบสถานะระบบ", "alert ถี่เกินไป", "ตั้งค่า threshold", "ติดตามการใช้ CPU", "เซิร์ฟเวอร์ล่ม"]
keywords_en: ["alerting rules", "SNMP polling", "uptime check", "golden signals", "alert fatigue", "SLO burn rate", "metrics exporter"]
related: ["capacity-planning", "automation-monitoring", "security-log-analysis", "siem-analysis"]
defers_to: ["ports"]
---
# infrastructure-monitoring

## When to use
- A team gets paged repeatedly for non-actionable alerts and needs thresholds retuned.
- A new server group or service has no CPU, memory, disk, or availability coverage.
- An outage was found by users first and the detection gap must be closed.

## When NOT to use
- Forecasting when resources run out: use `capacity-planning`.
- Investigating suspicious events in security logs: use `security-log-analysis`.

## Procedure
1. Confirm the authorized scope (hosts, networks, accounts) and which monitoring stack is actually in use; do not assume one.
2. Inventory assets and classify by criticality; list existing checks and alert history for the last 30 days.
3. Choose signals per layer: USE (utilization, saturation, errors) for hosts and RED (rate, errors, duration) for services; add disk free %, inode use, certificate expiry, and backup job success.
4. Set thresholds from observed baselines (for example p95 over 2 weeks), not defaults; require a sustained duration before firing to avoid flapping.
5. Define severity, owner, and routing for each alert, with a runbook link; every page must be actionable.
6. Check that exporter or agent listening ports are claimed through the port registry and restricted to the collector's address.
7. Test each alert by simulating the condition in a non-production target, and confirm the notification arrives.
8. Record changes with a rollback step (previous rule file or config version).

## Output
A monitoring plan: asset table, signal and threshold table with rationale, alert routing matrix, runbook links, and a change and rollback note.

## Verify
- Every critical asset has at least one availability check and one saturation metric.
- Each alert maps to a named owner and a documented action.
- A simulated fault fired the alert within the expected delay and the alert cleared on recovery.
