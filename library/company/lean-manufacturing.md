---
name: lean-manufacturing
group: manufacturing-supply-chain
description: "Applies lean tools such as value stream mapping, takt, kanban sizing, SMED and 5S to remove waste on a production line. Use for flow, WIP and lead-time improvement."
keywords_th: ["ลีน", "ลดความสูญเปล่า", "แผนผังสายธารคุณค่า", "คัมบัง", "ลด WIP", "5ส", "ลด lead time", "ปรับปรุงต่อเนื่อง"]
keywords_en: ["value stream mapping", "VSM", "kanban sizing", "SMED", "5S", "seven wastes", "kaizen", "pull system"]
related: ["oee-analysis", "process-optimization", "downtime-analysis", "yield-analysis"]
---
# lean-manufacturing

## When to use
- Lead time is much longer than processing time and WIP piles up between stations.
- Changeovers are long and block small-lot production.
- A kaizen event needs a structured current-state and future-state map.

## When NOT to use
- Measuring availability, performance and quality losses of one machine: use `oee-analysis`.
- Investigating a single stoppage cause: use `downtime-analysis`.

## Procedure
1. Define the product family and walk the actual flow (gemba); record cycle time, changeover, uptime, batch size, WIP and inventory days per step.
2. Draw the current-state value stream map; compute lead time = sum of waiting plus processing, and value-added ratio = processing time / lead time.
3. Compute takt time = available time / customer demand and mark steps whose cycle time exceeds it.
4. Classify waste by the seven categories (transport, inventory, motion, waiting, overproduction, overprocessing, defects) with evidence for each.
5. Size kanban: cards = demand during lead time × (1 + safety factor) / container quantity; confirm the safety factor with the user.
6. For changeovers, split internal and external setup (SMED) and convert what can be done while running.
7. Draw the future-state map with supermarkets or FIFO lanes, pacemaker process and leveling.
8. Define pilot scope, owner and measures before rollout.

## Output
Current and future state maps, waste register with quantified impact, kanban sizing table, and a prioritized action plan with owners.

## Verify
- Future lead time is lower than current and the calculation reconciles step by step.
- Kanban quantities cover demand over replenishment time at the stated safety factor.
- Every improvement keeps safety and quality checkpoints from the current process.
