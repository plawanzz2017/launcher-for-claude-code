---
name: supply-chain-risk
group: manufacturing-supply-chain
description: "Identifies and scores supply chain risks across suppliers, materials and lanes, with mitigation and recovery-time analysis. Use for single-source exposure or disruption planning."
keywords_th: ["ความเสี่ยงซัพพลายเชน", "ซัพพลายเออร์รายเดียว", "การหยุดชะงักของวัสดุ", "ประเมินความเสี่ยงผู้ขาย", "แผนสำรองวัตถุดิบ", "วัตถุดิบขาดแคลน"]
keywords_en: ["supply disruption", "single source risk", "supplier risk scoring", "time to recover", "risk heat map", "tier-n mapping", "FMEA", "mitigation plan"]
related: ["risk-register", "supplier-evaluation", "business-continuity", "safety-stock-calculation"]
---
# supply-chain-risk

## When to use
- A critical component depends on one supplier, one port or one region and the exposure must be quantified.
- Planning for a disruption scenario such as a plant closure or a long shipping delay.
- Preparing a ranked risk list for management with mitigation owners.

## When NOT to use
- Maintaining a general project risk log: use `risk-register`.
- Scoring suppliers for award decisions: use `supplier-evaluation`.

## Procedure
1. Map the BOM to suppliers, sites and transport lanes; mark single-source, sole-site and long-lead items. Extend to tier-2 where data exists.
2. Define the risk categories (supply, logistics, financial, geopolitical, quality) and the scales for probability and impact with the user.
3. Score each risk: exposure = probability × impact; for failure-mode style ranking use RPN = severity × occurrence × detection.
4. Estimate time-to-recover per node and time-to-survive from stock cover = on-hand / daily usage; flag items where recovery exceeds survival.
5. Quantify impact: revenue or production lost per day of shortage, expedite cost, and requalification lead time for alternates.
6. Choose mitigations (dual sourcing, buffer stock, alternate material, contract terms) and estimate cost against avoided loss.
7. Assign owner, trigger indicator and review date to each mitigation.

## Output
A risk register with scores, a heat map by probability and impact, a table of recovery versus survival time per critical item, and a costed mitigation plan.

## Verify
- Every critical BOM item appears in the exposure table with a supplier and site.
- Stock cover days recompute from on-hand and usage figures.
- Each top risk has a named owner and a measurable trigger.
