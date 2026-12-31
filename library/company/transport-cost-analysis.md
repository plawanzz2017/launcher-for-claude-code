---
name: transport-cost-analysis
group: manufacturing-supply-chain
description: "Analyzes inbound and outbound freight cost per unit, lane and mode, and builds landed cost. Use to compare carriers, find cost drivers, or size consolidation savings."
keywords_th: ["ต้นทุนขนส่ง", "ค่าขนส่งต่อหน่วย", "วิเคราะห์ค่าระวาง", "เปรียบเทียบผู้ขนส่ง", "landed cost", "ต้นทุนโลจิสติกส์", "ค่าขนส่งต่อกิโลเมตร"]
keywords_en: ["freight cost", "landed cost", "cost per tonne-km", "carrier comparison", "LTL vs FTL", "cost to serve", "freight audit", "Incoterms"]
related: ["logistics-planning", "route-optimization", "procurement-analysis", "production-cost-analysis"]
---
# transport-cost-analysis

## When to use
- Comparing road, sea and air quotes for the same lanes and deciding the cheapest mode that still meets lead time.
- Explaining why freight cost per unit rose month over month (volume mix, fuel surcharge, low truck fill).
- Building landed cost per SKU for a purchasing or pricing decision.

## When NOT to use
- Choosing the physical vehicle path or stop sequence: use `route-optimization`.
- Product cost roll-up beyond freight: use `production-cost-analysis`.

## Procedure
1. Collect shipment lines: origin, destination, mode, Incoterm, weight, volume, pallets, invoice cost, accessorials. Confirm currency and period.
2. Reconcile freight invoices to shipment count and total; list unmatched lines before analysis.
3. Compute chargeable weight = max(actual kg, volumetric kg). Confirm the carrier's volumetric divisor from the contract (air commonly L×W×H cm / 6000, but verify).
4. Compute cost per kg, per pallet, per unit and per tonne-km per lane; separate base rate, fuel surcharge and accessorials.
5. Compute truck fill rate = shipped load / vehicle capacity; flag lanes under the target and estimate consolidation saving.
6. Landed cost = purchase price + freight + insurance + duty + handling; allocate freight by weight, volume or value and state the key.
7. Run a sensitivity on volume, fuel index and exchange rate.

## Output
A lane-by-mode cost table, a landed-cost-per-SKU table, ranked savings options with assumptions, and a list of invoice anomalies.

## Verify
- Sum of allocated freight equals total invoiced freight (zero rounding gap).
- Chargeable weight is never below actual weight.
- Re-running one lane by hand reproduces its cost per unit.
