---
name: process-optimization
group: project-workflow-automation
description: "Improve an existing process using baseline measurement, bottleneck analysis, Little's Law and waste removal, with before/after metrics. Pick it to cut cycle time, rework or cost."
keywords_th: ["ปรับปรุงกระบวนการ", "ลดรอบเวลา", "คอขวด", "ลดความสูญเปล่า", "ลดงานซ้ำ", "เพิ่มประสิทธิภาพขั้นตอนงาน"]
keywords_en: ["cycle time reduction", "bottleneck", "Little's Law", "value-added ratio", "DMAIC", "waste elimination", "throughput"]
related: ["process-mining", "lean-manufacturing", "root-cause-analysis", "business-process-modeling"]
---
# process-optimization

## When to use
- An approval or fulfillment process takes too long and the cause is unknown.
- Rework or error rates are high and a redesign is being considered.
- Justifying an automation project with measured before/after numbers.

## When NOT to use
- The process is not yet documented: use `business-process-modeling`.
- Analysis must come from system event logs: use `process-mining`.

## Procedure
1. Define the problem, scope and one primary metric (for example end-to-end cycle time) with a target agreed by the owner.
2. Measure the baseline: sample size n, mean and standard deviation of cycle time per step, plus rework rate; quote n and spread, and repeat the sample if spread exceeds the expected gain.
3. Separate touch time from wait time; value-added ratio = value-added time / total cycle time.
4. Find the bottleneck: step with the highest utilization or longest queue; check with Little's Law, WIP = throughput x cycle time.
5. Find root causes of the bottleneck and rework with a 5 Whys or Pareto chart of defect reasons.
6. Choose changes by eliminate, combine, reorder, simplify; estimate effect and cost for each and rank by effort versus impact.
7. Pilot one change at a time, measure the same metrics with the same method, and compare.
8. Define controls: dashboard, owner, review cadence and trigger thresholds.

## Output
Baseline report, bottleneck and root-cause analysis, ranked improvement list, pilot results with before/after metrics, and control plan.

## Verify
- Before and after use identical definitions, sources and sample method.
- Improvement exceeds measurement noise (compare difference to standard deviation).
- Fixing one step did not move the bottleneck elsewhere unnoticed.
