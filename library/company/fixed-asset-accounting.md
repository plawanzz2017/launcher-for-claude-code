---
name: fixed-asset-accounting
group: finance-accounting-audit
description: "Maintain and reconcile the fixed asset register: additions, disposals, capitalization tests, impairment flags, and GL tie-out. Pick for asset roll-forward and period-end close."
keywords_th: ["ทะเบียนสินทรัพย์ถาวร", "ซื้อสินทรัพย์", "จำหน่ายสินทรัพย์", "ตีราคาด้อยค่า", "กระทบยอดสินทรัพย์", "ตัดจำหน่ายสินทรัพย์"]
keywords_en: ["asset register", "capitalization policy", "asset roll-forward", "disposal gain loss", "impairment", "PP&E", "asset tagging"]
related: ["depreciation-analysis", "reconciliation", "general-ledger-analysis", "it-asset-management"]
---
# fixed-asset-accounting

## When to use
- Month-end or year-end: reconcile the asset register to the GL control accounts.
- Deciding whether an invoice is capex or expense under the capitalization policy.
- Recording a disposal, transfer, or write-off and computing gain or loss.

## When NOT to use
- Depreciation method, life, and charge testing alone: use `depreciation-analysis`.
- Tracking IT hardware for operations rather than accounting: use `it-asset-management`.

## Procedure
1. Confirm the period, the capitalization threshold, the useful-life policy, and the applicable standard (for example TAS 16 / IAS 16, to be confirmed with the user).
2. Export the register and GL balances for cost and accumulated depreciation.
3. Build the roll-forward per class: opening cost + additions - disposals +/- transfers = closing cost; do the same for accumulated depreciation.
4. Test additions: sample invoices for capital nature, date in service, and cost components (purchase price, installation, directly attributable costs).
5. Test disposals: gain/loss = proceeds - (cost - accumulated depreciation at disposal date); confirm approval and removal from the register.
6. Flag impairment indicators (idle, damaged, or obsolete assets) for assessment under the applicable standard.
7. List assets that are fully depreciated but still in use, or have no tag or location.

## Output
A roll-forward schedule per asset class, a register-to-GL reconciliation, an additions/disposals test table, and an exceptions list.

## Verify
- Register totals equal GL control accounts, or every difference is itemized.
- Roll-forward opening equals last period's closing.
- Disposal gain/loss agrees to the posted journal.

## Limits
This supports bookkeeping and review, not professional accounting advice. Impairment judgments and policy changes need a qualified accountant and approval.
