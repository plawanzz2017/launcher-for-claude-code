---
name: operational-analysis
group: business-intelligence-analytics
description: "Analyze throughput, cycle time, SLA attainment, utilization and bottlenecks from operational data. Use to find where a process loses time, capacity or quality."
keywords_th: ["วิเคราะห์การปฏิบัติการ", "คอขวด", "รอบเวลา", "SLA", "อัตราการใช้กำลังผลิต", "ประสิทธิภาพกระบวนการ"]
keywords_en: ["cycle time", "bottleneck analysis", "SLA attainment", "throughput", "Little's law", "utilization"]
related: ["process-optimization", "process-mining", "oee-analysis", "capacity-planning"]
---
# operational-analysis

## When to use
- Orders ship late and you must locate the step where the delay accumulates.
- A support or fulfillment team needs SLA attainment and backlog trends by week.
- Capacity looks tight and you must compare utilization across stations or teams.

## When NOT to use
- Machine availability, performance and quality losses are the focus: use `oee-analysis`.
- You are redesigning the process itself: use `process-optimization`.

## Procedure
1. Define each KPI and its clock: start event, end event, business-hours or calendar time, and time zone.
2. Extract event timestamps per case and drop or flag cases with missing or out-of-order stamps.
3. Compute stage durations, lead time (order to delivery) and cycle time (work start to finish); report p50, p90 and p95, not only the mean.
4. Check flow consistency with Little's law: WIP = throughput x cycle time; large gaps point to data or definition errors.
5. Utilization = busy time / available time per resource; rank stages and mark any above about 85% as bottleneck candidates.
6. SLA attainment = cases within target / closed cases in the period; treat open overdue cases separately to avoid survivorship bias.
7. Segment by shift, site, product and priority to see where the tail comes from.
8. Use a control chart (individual or p-chart) to separate special causes from normal variation, then recommend actions.

## Output
An operations report: KPI definitions, stage-time table with percentiles, utilization ranking, SLA trend chart, bottleneck finding and prioritized actions.

## Verify
- Stage durations add up to total lead time for each sampled case.
- SLA percentage counts the same case population as the ticket or order source.
- Percentile results do not change materially after excluding the flagged bad-timestamp cases.
