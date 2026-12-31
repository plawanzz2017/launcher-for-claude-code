---
name: sap-gl-reconciliation
group: erp-sap-enterprise-systems
description: "Reconcile SAP general ledger balances to subledgers and CO: GL totals vs line items, inventory vs material valuation, FI vs CO. Use at period-end to find and explain differences."
keywords_th: ["กระทบยอดบัญชีแยกประเภท SAP", "GL reconciliation", "ปิดงวดบัญชี", "ยอดสต็อกกับบัญชี", "FI กับ CO", "ผลต่างยอดคงเหลือ", "ตรวจสอบ ACDOCA"]
keywords_en: ["GL reconciliation", "ACDOCA", "BKPF BSEG", "FBL3N FAGLB03", "inventory to GL", "FI CO reconciliation", "GR/IR clearing"]
related: ["general-ledger-analysis", "reconciliation", "bank-reconciliation", "sap-fi-analysis"]
---
# sap-gl-reconciliation

## When to use
- Reconcile an inventory GL account to the material valuation total at period end.
- Explain differences between FI postings and CO line items for the same period.
- Clear or analyze GR/IR and other clearing accounts with open items.

## When NOT to use
- Bank statement matching: use `bank-reconciliation`.
- Analytic review of GL trends without reconciling: use `general-ledger-analysis`.

## Procedure
1. Confirm release (ECC classic or new GL, or S/4HANA), company code, ledger, fiscal year, period, and currency type; record them.
2. Pull the GL balance by account: in S/4HANA from ACDOCA (check ledger RLDNR), in ECC from the totals tables and line items (BKPF/BSEG, BSIS/BSAS); confirm the table set in the system.
3. Verify totals vs line items: opening balance + period debits - credits = closing balance, per account.
4. Inventory: compare the GL account to the valuation total (MBEW values or report MB5L); differences usually come from postings with no account assignment, manual postings or open periods.
5. FI vs CO: sum CO line items (COEP, or ACDOCA with cost object fields) against FI postings per cost element/account; list unmatched documents by reference document.
6. For clearing accounts, list open items older than the agreed threshold with document number, date and amount.
7. Classify every difference: timing, manual posting, rounding, missing mapping, unexplained.
8. Record the unexplained remainder and state it, never plug it.

## Output
A reconciliation sheet (account, GL balance, subledger balance, difference, classified cause) and a document-level list for each difference.

## Verify
- Opening plus movement equals closing for every account.
- Classified differences sum exactly to the total difference.
- Same company code, ledger, period and currency are used on both sides.
