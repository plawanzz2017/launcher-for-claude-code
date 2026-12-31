---
name: system-design
group: programming-software-engineering
description: "Designs a system to meet load, latency and availability targets: data model, APIs, caching, queues and failure handling with back-of-envelope sizing. Pick it for scale and reliability questions."
keywords_th: ["ออกแบบระบบ", "รองรับผู้ใช้จำนวนมาก", "คำนวณโหลด", "ออกแบบ API และฐานข้อมูล", "แคช คิว", "ความพร้อมใช้งานสูง", "จุดล้มเหลว"]
keywords_en: ["back-of-envelope estimation", "scalability", "high availability", "caching strategy", "message queue", "SLO", "single point of failure", "sharding"]
related: ["software-architecture", "capacity-planning", "api-design", "database-design"]
defers_to: ["engineering-core", "ports"]
---
# system-design

## When to use
- A service must support a stated traffic level and the components need sizing.
- An existing system is slow or falls over and the bottleneck-driven redesign must be argued.
- A new feature needs data flow, storage choice and failure behavior designed end to end.

## When NOT to use
- Choosing module boundaries and layering inside a codebase: use `software-architecture`.
- Only tuning one slow SQL statement: use `sql-optimizer`.

## Procedure
1. Pin down functional scope and targets: peak requests per second, read/write ratio, data size growth, latency percentile (p95/p99), availability SLO, consistency needs. Mark unknown numbers as "to be confirmed".
2. Estimate load: requests/day divided by 86,400 gives average rate; apply a peak factor; storage = records x size x retention x replication factor.
3. Define the data model and access patterns first; choose the store (relational, key-value, search) from those patterns.
4. Define API contracts: resources, idempotency for retried writes, pagination, error model, versioning.
5. Place caching (what, TTL, invalidation), queues for async work, and rate limits. State the delivery guarantee and how duplicates are handled.
6. Walk every component for failure: timeout, retry with backoff and jitter, circuit breaker, degraded mode, backup and restore target (RPO/RTO).
7. Address security and observability: authentication path, secrets handling, metrics, logs, alerts tied to the SLO.
8. Assign network ports only through the project port registry, never from memory.

## Output
A design document: requirements and numbers, component diagram, data model, API sketch, failure analysis table, and open questions.

## Verify
- Sizing arithmetic is shown and reproducible from stated inputs.
- Every component has a named failure mode and response.
- No design element exists that no requirement or number justifies.
