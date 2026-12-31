---
name: payroll-reconciliation
group: hr-legal-administration
description: "Reconciles payroll register to GL, bank payment file and tax or social security filings, and explains variances. Pick it for month-end payroll close checks."
keywords_th: ["กระทบยอดเงินเดือน", "ตรวจสอบเงินเดือน", "สรุปยอดจ่ายเงินเดือน", "ภาษีหัก ณ ที่จ่าย", "ประกันสังคม", "เทียบยอดบัญชีเงินเดือน", "ผลต่างเงินเดือน"]
keywords_en: ["payroll audit", "gross to net", "payroll variance", "payroll register", "withholding tax reconciliation", "payroll GL tie-out", "payroll close"]
related: ["reconciliation", "bank-reconciliation", "general-ledger-analysis", "variance-analysis"]
---
# payroll-reconciliation

## When to use
- Month-end tie-out of the payroll register to salary expense and liability accounts.
- Investigating why net pay paid differs from the payroll calculation.
- Checking withholding tax and social security amounts against the filings.

## When NOT to use
- Generic bank statement matching: use `bank-reconciliation`.
- Analysing budget vs actual labour cost trends: use `variance-analysis`.

## Procedure
1. Confirm period, entities, authorization to access payroll data, and the sources: register, GL trial balance, bank payment file, tax and social security filings.
2. Recompute gross-to-net per employee: gross − withholding tax − employee social security − other deductions = net; sample or test all rows.
3. Tie totals: register gross to GL salary expense, deductions to liability accounts, net to bank file total and count.
4. Compare employee counts: payroll vs HR master (joiners, leavers, unpaid leave) to catch ghost or missing employees.
5. Compare to the prior month by employee; flag changes above a set tolerance and rows with no approved change form.
6. Confirm statutory rates, ceilings and filing deadlines with the current official source rather than memory.
7. Classify each difference (timing, error, unapproved change) and propose correcting entries for approval.
8. Mask national IDs and bank accounts in the report.

## Output
A reconciliation schedule (source, amount, difference, explanation), an exception list with proposed adjustments, and a sign-off block.

## Verify
- Every total ties within zero or a documented rounding tolerance.
- Net pay count equals bank file line count.
- Every month-on-month change has an approved document.

## Limits
This is not accounting, tax or legal advice. Tax treatment, filings and corrections need a qualified accountant or payroll professional; payroll data is highly confidential.
