---
name: accounts-payable
group: finance-accounting-audit
description: "Process and review supplier invoices: three-way match, duplicate and tax checks, aging, accruals and AP-to-GL tie-out. Pick it for payment runs, vendor audits or close."
keywords_th: ["เจ้าหนี้การค้า", "จับคู่ใบแจ้งหนี้", "ใบแจ้งหนี้ซ้ำ", "อายุเจ้าหนี้", "ภาษีหัก ณ ที่จ่าย", "รอบจ่ายเงินซัพพลายเออร์", "ค้างจ่าย"]
keywords_en: ["three-way match", "duplicate invoice detection", "AP aging", "GRNI accrual", "vendor master changes", "payment run review", "withholding tax", "DPO"]
related: ["purchase-price-variance", "reconciliation", "approval-workflow", "procurement-policy"]
---
# accounts-payable

## When to use
- Reviewing an invoice batch before a payment run.
- Closing the period: AP aging, unrecorded liabilities and goods-received-not-invoiced accruals.
- Investigating suspected duplicate payments or vendor master changes.

## When NOT to use
- Explaining price differences against standard or PO price: use `purchase-price-variance`.
- Designing who approves what: use `approval-matrix`.

## Procedure
1. Confirm entity, period, currency and the payment terms and tolerance policy.
2. Three-way match each invoice to PO and goods receipt on quantity, unit price and total; list those outside tolerance.
3. Detect duplicates on vendor + invoice number + amount, then fuzzy variants (trailing characters, same amount and date).
4. Check tax: valid tax invoice fields, input VAT eligibility, and withholding tax category and rate; confirm current rates with the tax owner.
5. Review vendor master changes (bank account, address) in the period for segregation of duties and call-back verification.
6. Build aging buckets (current, 1-30, 31-60, 61-90, 90+ days past due) and DPO = AP / COGS x days.
7. Estimate accruals for received but uninvoiced goods and services at period end.
8. Tie the AP subledger total to the GL control account.

## Output
An exceptions list (invoice, vendor, issue, amount, action), an aging schedule, an accrual proposal and a subledger-to-GL tie-out.

## Verify
- Subledger total equals the GL control balance, or the difference is itemized.
- Matched plus exception invoice counts equal the batch count.
- No payment is released on an unresolved duplicate or bank-detail flag.

## Limits
Tax treatment, payment authority and control conclusions require a qualified accountant, tax adviser or auditor; this output is not professional advice.
