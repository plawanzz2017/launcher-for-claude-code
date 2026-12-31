---
name: depreciation-analysis
group: finance-accounting-audit
description: "Recompute and test depreciation by method and useful life, compare book vs tax, and explain period variances. Pick when checking depreciation charges or changing estimates."
keywords_th: ["ค่าเสื่อมราคา", "วิธีเส้นตรง", "อายุการใช้งาน", "มูลค่าซาก", "ค่าเสื่อมราคาทางภาษี", "เปลี่ยนประมาณการ"]
keywords_en: ["straight-line", "declining balance", "units of production", "residual value", "useful life", "book tax difference", "depreciation recompute"]
related: ["fixed-asset-accounting", "variance-analysis", "financial-reporting", "general-ledger-analysis"]
---
# depreciation-analysis

## When to use
- Auditing whether the booked monthly depreciation matches an independent recomputation.
- Assessing the effect of changing a useful life or residual value.
- Building the book-vs-tax depreciation difference for deferred tax.

## When NOT to use
- Register maintenance, additions, and disposals: use `fixed-asset-accounting`.
- Explaining non-depreciation P&L variances: use `variance-analysis`.

## Procedure
1. Confirm policy by asset class: method, useful life, residual value, start-of-depreciation convention (month of acquisition or in-service), and the standard applied.
2. Pull the register: cost, in-service date, accumulated depreciation, and carrying amount.
3. Recompute per asset. Straight-line: (cost - residual) / life. Declining balance: opening carrying amount x rate. Units of production: (cost - residual) x units used / total expected units.
4. Compare recomputed vs booked by asset and class; investigate differences above a set tolerance.
5. Check for charges after full depreciation, missing charges, and wrong start dates.
6. For an estimate change, apply it prospectively: new charge = (carrying amount - new residual) / remaining life; do not restate prior periods.
7. Compute tax depreciation using rates confirmed from current tax rules, then the temporary difference.

## Output
A per-asset recomputation table, a variance list vs booked charges, the book-vs-tax difference schedule, and a note on any estimate change.

## Verify
- Carrying amount never falls below residual value.
- Sum of asset-level charges equals the GL depreciation expense.
- Accumulated depreciation roll-forward ties to the balance sheet.

## Limits
This is analysis support and not accounting or tax advice. Estimate changes and tax rates must be confirmed by a qualified accountant or tax advisor.
