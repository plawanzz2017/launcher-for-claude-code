---
name: maintenance-planning
group: manufacturing-supply-chain
description: "Plan preventive maintenance schedules, backlog and spares against the production plan and crew capacity. Use when building or rebalancing a PM program."
keywords_th: ["วางแผนบำรุงรักษา", "แผน PM", "งานค้างซ่อมบำรุง", "อะไหล่สำรอง", "ตารางหยุดเครื่อง", "กำลังคนช่างซ่อม"]
keywords_en: ["preventive maintenance schedule", "PM compliance", "maintenance backlog", "MTBF MTTR", "planned downtime", "spare parts"]
related: ["predictive-maintenance", "downtime-analysis", "oee-analysis", "capacity-planning"]
---
# maintenance-planning

## When to use
- Building an annual PM calendar for a line with limited shutdown windows.
- Maintenance backlog keeps growing and crew hours must be rebalanced.
- A critical machine needs a spares and task-interval review after repeated breakdowns.

## When NOT to use
- Sensor-driven failure forecasting: use `predictive-maintenance`.
- Diagnosing why past stoppages occurred: use `downtime-analysis`.

## Procedure
1. Collect asset list, criticality ranking, manufacturer PM tasks, failure history and the production plan (confirm the CMMS export format).
2. Rank assets by criticality (safety, quality, throughput impact, redundancy) and set the strategy per class.
3. Compute MTBF = operating time / failures, MTTR = repair time / failures, availability = MTBF / (MTBF + MTTR).
4. Set task intervals from manufacturer guidance and failure data; flag over- and under-maintained tasks.
5. Convert tasks to labour hours; backlog weeks = backlog hours / weekly crew hours available.
6. Place PM into planned production windows without exceeding crew capacity; check lockout/tagout and permit needs.
7. List required spares with lead time and min/max levels.
8. Define KPIs: PM compliance = PMs done on time / PMs scheduled, planned vs unplanned work ratio.

## Output
A PM calendar, labour-load table, spares list and KPI baseline with assumptions.

## Verify
- Scheduled hours per week do not exceed crew capacity after leave and breaks.
- No PM window collides with a committed production order.
- Every safety-critical task has isolation steps stated.
