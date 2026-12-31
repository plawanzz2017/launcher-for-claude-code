---
name: process-mining
group: business-intelligence-analytics
description: "Discover and analyze real process flows from event logs (case ID, activity, timestamp): variants, bottlenecks, rework and conformance. Pick it to see how a process actually runs."
keywords_th: ["วิเคราะห์กระบวนการจาก event log", "คอขวดในกระบวนการ", "ขั้นตอนจริงของงาน", "ระยะเวลาต่อเคส", "งานซ้ำ rework", "process discovery"]
keywords_en: ["event log", "process discovery", "variant analysis", "conformance checking", "bottleneck cycle time", "directly-follows graph"]
related: ["business-process-modeling", "process-optimization", "bpmn-generator", "root-cause-analysis"]
---
# process-mining

## When to use
- Order-to-cash, purchase-to-pay or ticket handling is slow and you need evidence of where cases wait.
- Compliance wants to know how many cases skip a mandatory approval step.
- You must compare the documented process with what the system logs show.

## When NOT to use
- Drawing a designed future-state flow: use `bpmn-generator`.
- Improving a process without any event data: use `process-optimization`.

## Procedure
1. Define scope, case notion (for example purchase order line) and questions; confirm data owner and access approval.
2. Extract an event table with case ID, activity, timestamp, resource; check the timestamp meaning (created vs changed) and timezone.
3. Clean: remove duplicate events, cases with missing start or end, test data; record counts removed.
4. Discover the model: directly-follows graph, then filter by variant frequency so the map stays readable while reporting the share of cases kept.
5. Compute performance: case throughput time, waiting time per transition (median and 90th percentile, not only mean), rework loops, handovers.
6. Run conformance against the reference model: fitness and the list of deviating variants, such as paid before approval.
7. Break results down by resource, product or period and quantify the bottleneck's contribution to total cycle time.

## Output
A process map, variant table with case share, bottleneck and rework table with times, conformance findings, and prioritized recommendations.

## Verify
- Case count and date range match the source system.
- Sum of transition times per case reconciles to its total throughput time.
- Findings survive a check that timestamps reflect real activity time, not batch posting.
