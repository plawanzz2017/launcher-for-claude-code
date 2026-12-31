---
name: yield-analysis
group: manufacturing-supply-chain
description: "Calculate first-pass and rolled throughput yield per process step and find where good output is lost. Use when output falls short of input-based plan or BOM yield."
keywords_th: ["วิเคราะห์ yield", "ผลผลิตได้", "อัตราผ่านครั้งแรก", "yield ต่อขั้นตอน", "ผลผลิตสะสม", "yield ตกต่ำ"]
keywords_en: ["first pass yield", "rolled throughput yield", "process yield", "yield loss", "DPMO", "mass balance"]
related: ["scrap-analysis", "oee-analysis", "process-optimization", "defect-analysis"]
---
# yield-analysis

## When to use
- A multi-step line delivers fewer good units than the plan implies and the loss step is unknown.
- BOM or routing yield assumptions must be validated before a production plan is released.
- Comparing yield between shifts, machines or material lots after a process change.

## When NOT to use
- Costing and cause ranking of discarded material: use `scrap-analysis`.
- Equipment availability, performance and quality losses together: use `oee-analysis`.

## Procedure
1. Define unit of count, step boundaries and what counts as good; confirm data source and period with the data owner.
2. Per step compute yield = good out / units in, and first-pass yield FPY = units passing without rework or retest / units started.
3. Compute rolled throughput yield RTY = product of FPY across all steps; compare to final yield that hides rework.
4. Check the mass balance per step: input = good + scrap + rework + WIP change.
5. Convert defect counts to DPMO = defects / (units x opportunities) x 1,000,000 only when opportunities are defined consistently.
6. Rank steps by RTY loss contribution; slice by machine, shift and lot, reporting n and spread per slice.
7. Back-calculate required input = planned output / expected yield and compare with the BOM quantity.
8. List improvement proposals with expected yield gain and capacity or safety impact.

## Output
A yield table by step with FPY, RTY and loss ranking, a BOM yield comparison, and an action list with assumptions.

## Verify
- RTY is not higher than the lowest step FPY.
- Step counts chain: output of step k equals input of step k+1 after adjusting for scrap and WIP.
- Slices with small n are flagged, not ranked as findings.
