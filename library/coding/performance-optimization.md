---
name: performance-optimization
group: programming-software-engineering
description: "Measure and reduce latency, CPU, memory or query cost in code by profiling, fixing the dominant bottleneck, and proving the gain with repeated benchmarks. Pick it for slow or heavy programs."
keywords_th: ["เพิ่มประสิทธิภาพโค้ด", "โปรแกรมช้า", "ลดการใช้หน่วยความจำ", "โปรไฟล์โปรแกรม", "คอขวดของระบบ", "ทำให้เร็วขึ้น", "query ช้า"]
keywords_en: ["profiling", "bottleneck", "latency p95", "memory leak", "flame graph", "benchmark", "N+1 query", "caching"]
related: ["database-performance", "web-performance", "load-testing", "sql-optimizer"]
defers_to: ["engineering-core"]
---
# performance-optimization

## When to use
- An endpoint, job or screen is slower than its target and the cause is unknown.
- Memory grows over time or a process is killed for exceeding limits.
- A hot loop, serialization step or database access pattern (such as N+1 queries) must be made cheaper.

## When NOT to use
- Slow SQL needing plan and index analysis: use `sql-optimizer`.
- Capacity testing of a whole deployed system: use `load-testing`.

## Procedure
1. Define the metric and target first: p50/p95 latency, throughput, peak RSS, or CPU seconds, on a stated input size and machine.
2. Build a repeatable benchmark with fixed data and pinned randomness. Run it at least 4 times after a warm-up and record mean, standard deviation and n. If the spread exceeds the gain you hope for, fix the measurement before tuning.
3. Profile instead of guessing: a sampling profiler or flame graph for CPU, an allocation or heap profiler for memory, query logs or EXPLAIN output for data access. Take the profile on realistic data.
4. Rank by share of total cost and attack the largest first, applying Amdahl's law: speeding up a 5% slice cannot yield more than 5%.
5. Choose the lowest-risk fix: remove repeated work, batch calls, add an index, fix N+1 with joins or prefetch, stream instead of loading everything, pick a better data structure or algorithm complexity, then cache only with a defined invalidation rule.
6. Re-measure with the same benchmark and compare against the baseline using the spread.
7. Check that behavior is unchanged by running the test suite and comparing outputs on the benchmark data.
8. Keep readability: document why the optimization exists and what it assumes.

## Output
A before/after table (metric, mean, sd, n), the profile evidence for the chosen bottleneck, the patch, and any trade-offs such as memory for speed or staleness from caching.

## Verify
- Improvement exceeds run-to-run noise across repeated runs, not a single sample.
- Functional tests and output comparisons still pass; the cache or batch path returns identical results.
- The gain holds at production-like data size, not only on a tiny fixture.
