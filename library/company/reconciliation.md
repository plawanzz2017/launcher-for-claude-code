---
name: reconciliation
group: spreadsheet-financial-modeling
description: "Match two spreadsheet datasets (ledger vs subledger, system vs report) by key, classify differences and prove opening plus movements equals closing. Use at period close."
keywords_th: ["กระทบยอด", "ตรวจสอบยอดตรงกัน", "ผลต่างระหว่างสองระบบ", "รายการค้างกระทบ", "ปิดงวดบัญชี", "จับคู่รายการ"]
keywords_en: ["tie-out", "match by key", "unreconciled items", "timing difference", "control total", "two-way match"]
related: ["bank-reconciliation", "sap-gl-reconciliation", "payroll-reconciliation", "data-validation"]
---
# reconciliation

## When to use
- A subledger (receivables, payables, inventory) must be agreed to the general ledger at month end.
- An exported system report must be matched to a finance workbook line by line.
- Two lists of invoices or transactions differ and the causes must be listed.

## When NOT to use
- Matching bank statements to the cash book: use `bank-reconciliation`.
- Reconciling SAP GL accounts from SAP tables: use `sap-gl-reconciliation`.

## Procedure
1. Confirm with the user: the two sources, the cut-off date, the match key, the tolerance and which source is the reference.
2. Normalize both sides: trim text, convert keys to the same type (text vs number), unify date formats and the sign convention, and remove duplicate headers and subtotal rows.
3. Record control totals for each source (row count, sum of amount) before any matching.
4. Match with XLOOKUP or SUMIFS on the key. If the key is not unique, aggregate first or add a second key such as date plus amount.
5. Classify each row: matched, amount difference beyond tolerance, in A only, in B only, or timing difference with a posting date after the cut-off.
6. Build the proof: balance A, plus items only in B, minus items only in A, plus or minus timing items, equals balance B. Remaining unexplained difference must be 0 or listed.
7. Age the open items and name an owner for each.

## Output
A workbook with normalized data for each source, a match-status column, an exceptions list, a proof block and a short summary with counts and amounts per category.

## Verify
- Control totals before and after normalization are identical.
- Matched plus unmatched rows equal the total rows on each side.
- The proof block shows an unexplained difference of 0, or that exact amount is listed.
