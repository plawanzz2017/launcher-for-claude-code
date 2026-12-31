---
name: general-ledger-analysis
group: finance-accounting-audit
description: "Analyze GL balances and journal entries: trial balance checks, roll-forwards, unusual-entry tests, suspense and cut-off. Pick it at period close or for audit support."
keywords_th: ["วิเคราะห์บัญชีแยกประเภท", "งบทดลอง", "รายการปรับปรุง", "ตรวจสอบ journal entry", "ปิดงวดบัญชี", "บัญชีพัก", "รายการผิดปกติ"]
keywords_en: ["trial balance", "journal entry testing", "Benford's law", "suspense account", "period-end cutoff", "account roll-forward", "manual journals", "unusual postings"]
related: ["sap-gl-reconciliation", "reconciliation", "fraud-indicator-analysis", "internal-audit"]
---
# general-ledger-analysis

## When to use
- Period close needs balance validation and review of unusual postings.
- Auditors or controllers ask for journal entry testing on an extract.
- A balance moved unexpectedly and the drivers must be found.

## When NOT to use
- Matching bank or subledger statements line by line: use `reconciliation`.
- SAP-specific FI reconciliation with table logic: use `sap-gl-reconciliation`.

## Procedure
1. Confirm entity, ledger, period range, chart of accounts version and the extract's source and date.
2. Check completeness: total debits = total credits, and opening balance + period movement = closing balance for each account.
3. Compare the trial balance to the prior period and budget; list accounts moving beyond an agreed threshold.
4. Profile entries: manual vs system source, posting date vs document date, weekend or after-hours postings, round amounts, reversals, entries by users with unusual account combinations.
5. Test document number sequences for gaps and duplicates.
6. Run a first-digit (Benford) distribution only on large natural-amount populations, and treat deviation as a lead, not proof.
7. Review suspense, clearing and intercompany accounts for aged items, and test cut-off around period end.
8. Group exceptions by risk and request supporting documents for the top items.

## Output
An exceptions schedule (document no., account, amount, reason flagged, support requested), a movement analysis, and a summary of tests run with population sizes.

## Verify
- Extract totals agree to the system trial balance.
- Row counts before and after filtering reconcile.
- Each flagged entry traces to a source document or is marked unresolved.

## Limits
Flags are indicators, not findings of error or fraud. Conclusions, adjustments and audit opinions need a qualified accountant or auditor; this output is not professional advice.
