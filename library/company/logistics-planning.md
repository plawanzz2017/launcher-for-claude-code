---
name: logistics-planning
group: manufacturing-supply-chain
description: "Plan transport modes, load consolidation and lead times to compute total landed cost and service level. Use when sizing shipments or choosing freight routes."
keywords_th: ["วางแผนโลจิสติกส์", "ต้นทุนขนส่ง", "รวมโหลดสินค้า", "เลือกวิธีขนส่ง", "ต้นทุนรวมถึงปลายทาง", "ส่งตรงเวลา"]
keywords_en: ["landed cost", "load consolidation", "freight mode selection", "OTIF", "Incoterms", "lead time planning"]
related: ["route-optimization", "transport-cost-analysis", "warehouse-optimization", "supply-chain-risk"]
---
# logistics-planning

## When to use
- Choosing between road, sea and air for a material flow with a delivery deadline.
- Consolidating partial loads to cut cost per unit while meeting customer dates.
- Quoting total landed cost for a new supplier or customer lane.

## When NOT to use
- Stop sequencing and vehicle routing with time windows: use `route-optimization`.
- Auditing freight invoices and rate variance: use `transport-cost-analysis`.

## Procedure
1. Collect lanes, volumes per week, pack dimensions and weights, required delivery dates and the production plan (confirm Incoterms version and terms in each contract).
2. Compute lead time per mode = pickup + transit + customs + unloading + buffer; reject modes that miss the need date.
3. Compute load utilization = max(weight used / weight limit, cube used / cube limit); check legal axle and weight limits for the jurisdiction.
4. Test consolidation options: frequency vs lot size, milk-run, cross-dock; show inventory carrying cost against freight saved.
5. Compute landed cost = purchase price + freight + insurance + duty/tax + handling + carrying cost of in-transit stock.
6. Compute service level: OTIF = lines delivered on time and in full / total lines.
7. Test disruption cases: port delay, carrier failure, demand spike; keep a fallback lane.
8. Check dangerous goods, packaging and customs documents.

## Output
A lane-by-lane comparison table (mode, lead time, utilization, landed cost, OTIF risk), recommended plan and assumptions.

## Verify
- Recommended mode meets the need date including buffer.
- Load weight and cube never exceed vehicle limits.
- Landed cost includes every term required by the chosen Incoterm.
