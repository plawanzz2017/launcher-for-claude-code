---
name: tax-analysis
group: finance-accounting-audit
description: "Reconcile accounting profit to taxable profit, review VAT and withholding tax, and identify deferred tax items. Pick for tax-position review or filing preparation support."
keywords_th: ["วิเคราะห์ภาษี", "ภาษีเงินได้นิติบุคคล", "ภาษีมูลค่าเพิ่ม", "ภาษีหัก ณ ที่จ่าย", "รายจ่ายต้องห้าม", "ภาษีเงินได้รอการตัดบัญชี"]
keywords_en: ["tax reconciliation", "taxable income", "VAT review", "withholding tax", "non-deductible expenses", "deferred tax", "tax provision"]
related: ["general-ledger-analysis", "financial-reporting", "compliance-checklist", "payroll-reconciliation"]
---
# tax-analysis

## When to use
- Year-end: bridge accounting profit to taxable profit for the corporate income tax return.
- Monthly: tie output and input VAT in the ledger to the VAT returns.
- Review of withholding tax certificates against vendor payments.

## When NOT to use
- Payroll tax and pay-slip tie-out: use `payroll-reconciliation`.
- General ledger balance reconciliation without a tax angle: use `general-ledger-analysis`.

## Procedure
1. Confirm jurisdiction, entity type, period, and the current rates and rules from the tax authority's published sources (do not rely on memory for rates, thresholds, or deadlines).
2. Extract the trial balance and map accounts to tax categories.
3. Build the reconciliation: profit before tax, plus non-deductible expenses, less exempt income, plus or minus timing differences (depreciation, provisions), equals taxable profit.
4. Compute current tax = taxable profit x confirmed rate; compare with the booked tax expense.
5. Test VAT: tax-invoice totals vs ledger VAT accounts, by month, and list unmatched invoices.
6. Test withholding tax: payment type and rate applied vs the confirmed schedule, and certificates received.
7. Identify temporary differences for deferred tax (TAS 12 or the applicable standard) and compute deferred tax = difference x enacted rate.
8. List exceptions with document references.

## Output
A reconciliation workbook (profit bridge, VAT tie-out, withholding schedule, deferred tax schedule) and an exceptions list with source references.

## Verify
- Ledger totals agree to the trial balance before adjustments.
- Every adjustment cites a document or rule.
- Effective tax rate is explained against the statutory rate.

## Limits
This is analysis support, not tax advice. Filing positions, penalties, and interpretation of tax law need a licensed tax advisor or auditor.
