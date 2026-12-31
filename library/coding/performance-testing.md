---
name: performance-testing
group: quality-assurance-testing
description: "Measure response time, throughput and resource use against agreed targets, with repeated runs and percentiles. Pick it for baselines, SLO checks and regression comparisons."
keywords_th: ["ทดสอบประสิทธิภาพ", "วัดความเร็วระบบ", "ทดสอบ response time", "เกณฑ์ SLA", "หาคอขวด", "วัด latency", "เปรียบเทียบประสิทธิภาพ"]
keywords_en: ["latency percentile p95 p99", "throughput baseline", "SLO verification", "bottleneck analysis", "k6 JMeter Locust", "benchmark regression", "response time budget"]
related: ["load-testing", "stress-testing", "web-performance", "performance-optimization"]
defers_to: ["testplan"]
---
# performance-testing

## When to use
- Establishing a latency and throughput baseline before a refactor or migration.
- Checking whether a release still meets agreed response-time targets (SLO/SLA).
- Locating a bottleneck by correlating response times with CPU, memory, DB and network metrics.

## When NOT to use
- Behavior under expected concurrent user volume specifically: use `load-testing`.
- Pushing beyond capacity to find the breaking point: use `stress-testing`.

## Procedure
1. Confirm the targets with the owner (for example p95 under a stated ms at a stated request rate); if none exist, record that as an open item rather than inventing them.
2. Define the workload model from real traffic: transaction mix, think time, data volume, and the environment's likeness to production.
3. Pin sources of variation: fixed data set, warmed caches, same hardware, no other jobs, fixed random seeds.
4. Instrument the system under test (APM, DB slow-query log, OS counters) alongside the client-side tool; confirm the tool the project uses (k6, JMeter, Locust, Gatling).
5. Discard warm-up, then run at least 4 repetitions per scenario; report mean, standard deviation and n for each metric.
6. Use percentiles (p50/p95/p99) rather than averages; check the load generator itself is not saturated.
7. If run-to-run spread exceeds the difference you are trying to detect, state that the result is inconclusive.
8. Compare to the baseline and targets, then attribute slow transactions to a layer.

## Output
A report with workload model, environment, per-scenario table (mean, sd, n, p95, p99, error rate), comparison to targets, and ranked bottleneck findings.

## Verify
- Every quoted number has n and spread.
- Error rate and client CPU were checked, so failures are not hidden in the latency numbers.
- Test environment differences from production are stated.
