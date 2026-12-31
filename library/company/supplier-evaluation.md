---
name: supplier-evaluation
group: manufacturing-supply-chain
description: "Score and rank suppliers with a weighted scorecard covering quality, delivery, cost and risk from PO and receiving data. Pick it for selection, review or requalification."
keywords_th: ["ประเมินซัพพลายเออร์", "สกอร์การ์ดผู้ขาย", "คัดเลือกผู้จำหน่าย", "ส่งมอบตรงเวลา", "คุณภาพผู้ขาย", "จัดอันดับซัพพลายเออร์"]
keywords_en: ["supplier scorecard", "OTIF", "PPM defects", "vendor rating", "supplier qualification", "corrective action request"]
related: ["procurement-analysis", "supply-chain-risk", "vendor-contract-analysis", "quality-control"]
---
# supplier-evaluation

## When to use
- Annual or quarterly vendor review needs a ranked, evidence-based scorecard.
- Choosing among quoted suppliers for a new part where quality and delivery history matter.
- A supplier has repeated late or rejected lots and you need data for a corrective action discussion.

## When NOT to use
- Price and spend patterns across all vendors: use `procurement-analysis`.
- Exposure to disruption, single sourcing or geography: use `supply-chain-risk`.

## Procedure
1. Define criteria and weights with the user (for example quality, delivery, cost, responsiveness, risk); weights must sum to 100%. Do not invent weights.
2. Pull data: PO lines with promised and actual receipt dates, goods receipt quantities, inspection rejects, price history.
3. Compute delivery: on-time rate = lines received within the agreed window / total lines; OTIF adds quantity-in-full. State the window tolerance.
4. Compute quality: reject PPM = rejected units / received units x 1,000,000; also count of non-conformance reports and closure time.
5. Compute cost: price against the standard or benchmark, and total cost of ownership items such as freight and rework when available.
6. Normalize each criterion to a common scale (for example 0-100), apply weights, and rank.
7. Run sensitivity: shift each weight by plus or minus 10 points and note whether the ranking changes.
8. Confirm certificates and audit status from documents, not memory.

## Output
A scorecard table (supplier, each criterion score, weighted total, rank, rating band), a short finding list per supplier, and recommended actions.

## Verify
- Weights sum to 100% and every supplier has a score for every criterion or an explicit gap.
- Recomputing OTIF and PPM for one supplier from raw lines matches the table.
- The top rank is stable under the weight sensitivity test, or instability is stated.
