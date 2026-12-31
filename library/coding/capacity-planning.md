---
name: capacity-planning
group: cybersecurity-it-infrastructure
description: "Forecast CPU, memory, storage, network and licence demand from usage history and compute headroom and time-to-exhaustion. Use before hardware purchases, migrations or growth events."
keywords_th: ["วางแผนความจุ", "พยากรณ์การใช้ทรัพยากร", "ดิสก์จะเต็มเมื่อไหร่", "ขยายเซิร์ฟเวอร์", "headroom", "งบซื้อฮาร์ดแวร์", "แนวโน้มการใช้งาน"]
keywords_en: ["resource forecasting", "time to exhaustion", "growth rate", "headroom", "N+1 capacity", "peak utilization", "storage growth"]
related: ["infrastructure-monitoring", "virtualization", "load-testing", "performance-testing"]
---
# capacity-planning

## When to use
- A file server or database volume is growing and the date it fills must be estimated.
- A hypervisor cluster needs a decision on adding hosts before a new project lands.
- A budget request needs evidence for hardware or cloud sizing.

## When NOT to use
- Setting up alerts and dashboards: use `infrastructure-monitoring`.
- Measuring behavior under synthetic load: use `load-testing`.

## Procedure
1. Confirm scope, the resources in question, and the planning horizon (for example 12 months); name the data source for each metric.
2. Pull at least 90 days of history at consistent granularity; record gaps and any outages that distort the data.
3. Separate peak from average: use p95 or p99 for CPU and network, and daily maximum for disk and memory.
4. Fit the trend (linear regression, or growth percentage per month) and check for seasonality such as month-end or backup windows.
5. Compute time to exhaustion = (usable capacity - current usage) / growth rate per period; use usable capacity after reserves, not raw capacity.
6. Apply headroom policy (for example a target ceiling below 100%) and N+1 for failover; add known planned demand from the business.
7. Run best, expected and worst growth scenarios and state assumptions.
8. Recommend options with cost and lead time, plus the date by which a decision is needed.

## Output
A capacity report: metric table, trend chart, exhaustion date per scenario, assumptions list, and ranked recommendations with decision deadlines.

## Verify
- Back-test the model: predicting the last 30 days from the earlier data lands near the actual values.
- Units and capacity figures (usable vs raw, GB vs GiB) are consistent throughout.
- Failover capacity was calculated with one node removed, not total cluster capacity.
