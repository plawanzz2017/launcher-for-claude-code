---
name: stress-testing
group: quality-assurance-testing
description: "Push a system beyond planned capacity to find its breaking point, failure mode and recovery behavior. Pick it for resilience limits, not normal-load validation."
keywords_th: ["ทดสอบสเตรส", "หาจุดล่ม", "ทดสอบเกินขีดจำกัด", "ทดสอบการกู้คืนหลังล่ม", "ทดสอบความทนทาน", "ทดสอบ spike", "หาเพดานระบบ"]
keywords_en: ["breaking point", "spike test", "failure mode analysis", "recovery time", "resource exhaustion", "graceful degradation", "overload behavior"]
related: ["load-testing", "performance-testing", "capacity-planning", "disaster-recovery"]
defers_to: ["testplan"]
---
# stress-testing

## When to use
- Finding the load level at which error rate or latency breaks the agreed limits, and which component fails first.
- Checking graceful degradation: rate limiting, queue back-pressure, circuit breakers under overload.
- Measuring recovery time after a sudden traffic spike or a dependency outage.

## When NOT to use
- Validating behavior at expected peak: use `load-testing`.
- Denial-of-service against systems you do not own: out of scope; this skill is for authorized test environments only.

## Procedure
1. Get written authorization, an isolated environment and an agreed abort condition; never run against shared production or third-party services.
2. Take the load-test steady-state result as the starting point and define the stress profile: step-ramp, sudden spike, and resource-starvation variants (CPU, memory, disk, connection pool).
3. Define expected degradation up front: which errors are acceptable (for example 429/503 with Retry-After) and which are not (data loss, corruption, hangs).
4. Increase load in steps until a stop criterion occurs (error rate over the agreed threshold, latency over limit, resource saturation); record the load at each step.
5. Observe the failure mode: crash, deadlock, queue growth, cascading timeouts, memory growth; capture logs, heap or thread dumps.
6. Remove the load and measure time to recover to baseline; check for leftover bad state (stuck queues, orphaned locks, partial writes).
7. Repeat key steps at least 4 times; report mean, sd and n of the breaking-point load and recovery time.
8. Reconcile data integrity after the run (record counts, duplicates, failed transactions).

## Output
A stress report: profiles run, breaking-point load with spread, failure modes observed, recovery times, data-integrity result and recommended mitigations.

## Verify
- The breaking point is reproducible across repeats.
- Failure is attributed to a specific component with evidence (metrics or dumps), not guessed.
- Data integrity was checked after recovery.
