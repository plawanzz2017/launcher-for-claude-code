---
name: load-testing
group: quality-assurance-testing
description: "Simulate expected and peak concurrent users to check response times, error rates and capacity at target load. Pick it for pre-launch or seasonal-peak validation."
keywords_th: ["ทดสอบโหลด", "ทดสอบผู้ใช้พร้อมกัน", "จำลองผู้ใช้หลายคน", "ทดสอบก่อนเปิดระบบ", "รองรับกี่ user", "ทดสอบช่วงพีค", "ทดสอบ concurrent"]
keywords_en: ["concurrent users", "virtual users ramp-up", "soak test", "peak traffic simulation", "capacity validation", "k6 JMeter Gatling", "Little's law"]
related: ["performance-testing", "stress-testing", "capacity-planning", "web-performance"]
defers_to: ["testplan"]
---
# load-testing

## When to use
- Confirming a system holds its response-time and error targets at expected peak concurrency before launch.
- Running a soak (long-duration) test to expose memory leaks or connection-pool exhaustion.
- Validating autoscaling or capacity assumptions ahead of a campaign or seasonal peak.

## When NOT to use
- Finding the failure point beyond planned load: use `stress-testing`.
- Single-transaction speed analysis and baselines: use `performance-testing`.

## Procedure
1. Obtain the target load from analytics or business forecast (peak requests/s, concurrent sessions); mark it as an open item if unconfirmed.
2. Sanity-check the model with Little's Law: concurrency = throughput x average response time (including think time for sessions).
3. Build scripts for the dominant transactions with realistic data, correlated tokens and think times; parameterize data so caches are not unrealistically hot.
4. Confirm authorization and the target environment; do not run against shared production without written approval.
5. Ramp up in steps, hold at target load long enough to reach steady state, then ramp down; for soak tests hold for hours as agreed.
6. Monitor server CPU, memory, GC, DB connections, queue depth and the load generator's own CPU and network.
7. Repeat the steady-state run at least 4 times and report mean, sd and n of p95 latency, throughput and error rate.
8. Compare to targets and note the first resource that saturates.

## Output
A load report: workload model, ramp profile, steady-state results with spread, pass/fail against targets, resource graphs and the identified limiting component.

## Verify
- Achieved throughput matches the intended rate (no coordinated-omission or generator-limit distortion).
- Steady-state window excludes ramp periods.
- Test data volume and environment size are documented relative to production.
