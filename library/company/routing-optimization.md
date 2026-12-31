---
name: routing-optimization
group: manufacturing-supply-chain
description: "Optimizes manufacturing routings: operation sequence, work-center assignment, setup and run times, and line balance. Use to cut cycle time or relieve a bottleneck."
keywords_th: ["ปรับปรุง routing", "ลำดับขั้นตอนการผลิต", "สมดุลสายการผลิต", "คอขวด", "เวลามาตรฐาน", "ลด cycle time", "work center"]
keywords_en: ["manufacturing routing", "line balancing", "bottleneck analysis", "cycle time reduction", "takt time", "setup time", "work center load", "operation sequence"]
related: ["sap-routing-analysis", "process-optimization", "production-planning", "lean-manufacturing"]
---
# routing-optimization

## When to use
- A product's routing has long lead time and the sequence or work-center choice is suspect.
- One work center is overloaded while others idle and the line needs rebalancing.
- Standard times in the routing disagree with observed shop-floor times.

## When NOT to use
- Delivery vehicle paths and stop order: use `route-optimization`.
- Reading SAP routing tables only: use `sap-routing-analysis`.

## Procedure
1. Gather per operation: work center, setup time, run time per unit, queue and move time, yield, precedence constraints, and demand per period.
2. Compute takt time = available time per period / demand and compare with each operation's cycle time.
3. Compute work-center load = (setup/lot + run × lot size) × lots / available capacity; the highest ratio is the candidate bottleneck.
4. Confirm the bottleneck with observed WIP queues, not only calculated load.
5. Rebalance: shift or split operations within precedence rules, add parallel stations, or reduce setup with lot-size changes. Compute line efficiency = sum of task times / (stations × cycle time).
6. Check safety, quality inspection points and tooling constraints for every change.
7. Recompute throughput, lead time and cost per unit for the new routing against the old.

## Output
Before/after routing table (operation, work center, times, load %), the bottleneck statement, balance efficiency, and a ranked change list with expected gain and risk.

## Verify
- No work center exceeds 100% of available capacity in the proposed plan.
- Every precedence relation in the original routing still holds.
- Total value-added time is unchanged unless a change explicitly removes work.
