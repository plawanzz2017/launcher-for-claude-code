---
name: sap-fi-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP Financial Accounting data: documents, open items, AP/AR, GL balances and posting logic. Pick it for FI questions on BKPF/BSEG, BSIK/BSAK, FAGLFLEXA."
keywords_th: ["วิเคราะห์ SAP FI", "บัญชีแยกประเภท SAP", "เอกสารบัญชี", "เจ้าหนี้ลูกหนี้ SAP", "งบทดลอง SAP", "รายการค้าง SAP", "ปิดงวดบัญชี"]
keywords_en: ["SAP FI", "BKPF BSEG", "open items BSIK BSID", "GL balance FAGLFLEXT", "posting key", "document type", "period close"]
related: ["sap-gl-reconciliation", "general-ledger-analysis", "sap-co-analysis", "accounts-payable"]
---
# sap-fi-analysis

## When to use
- A user needs vendor or customer open items at a key date from the FI sub-ledger tables.
- GL account balances for a company code and period must be explained from line items.
- Posting logic is questioned: which document type, posting key and account determination created an entry.

## When NOT to use
- The task is specifically proving sub-ledger to GL agreement: use `sap-gl-reconciliation`.
- Cost center or internal order reporting is the question: use `sap-co-analysis`.

## Procedure
1. Fix scope: company code (BUKRS), fiscal year (GJAHR), period, ledger (classic vs new GL; confirm if FAGL tables are active), currency.
2. Select headers from BKPF and items from BSEG (or index tables BSIS/BSAS, BSIK/BSAK, BSID/BSAD); join on MANDT, BUKRS, BELNR, GJAHR.
3. Apply sign logic: SHKZG = S debit, H credit; use DMBTR (local) vs WRBTR (document currency) deliberately.
4. For open items at a past key date, use clearing date AUGDT > key date or blank, not the current status.
5. Exclude reversed documents (STBLG/XREVERSAL) and parked documents (VBKPF) unless asked.
6. Compare derived balances to GL totals (FAGLFLEXT or GLT0, confirm which is used) per account and period.
7. Document differences with document numbers and causes (manual postings, FX revaluation, clearing).

## Output
A workbook or report with: scope sheet, line-item extract, balance by account/period, open items listing, and a differences table with document references.

## Verify
- Debit total equals credit total per document and overall.
- Derived balances tie to GL totals per account and period within zero (or a stated rounding tolerance).
- Open-item totals at the key date match the sub-ledger reconciliation account.
