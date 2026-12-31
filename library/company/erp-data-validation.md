---
name: erp-data-validation
group: erp-sap-enterprise-systems
description: "Validate ERP data for completeness, uniqueness, referential integrity, domain rules and control-total reconciliation. Pick it to prove extracted or migrated ERP data is correct."
keywords_th: ["ตรวจสอบข้อมูล ERP", "ความครบถ้วนข้อมูล", "ตรวจข้อมูลซ้ำ", "กระทบยอดข้อมูล", "referential integrity", "ตรวจหลังโหลด", "คุณภาพข้อมูล"]
keywords_en: ["ERP data quality", "control totals", "referential integrity check", "orphan records", "debit credit balance", "post-load validation", "validation rules"]
related: ["data-validation", "reconciliation", "data-profiling", "sap-gl-reconciliation"]
---
# erp-data-validation

## When to use
- Proving a data extract or migration load matches the source ERP.
- Building a rule set for master and transaction data before it enters a warehouse or new system.
- Investigating why report totals differ from ledger totals.

## When NOT to use
- Reconciling general ledger balances in detail: use `sap-gl-reconciliation`.
- Non-ERP file validation: use `data-validation`.

## Procedure
1. Define scope: client, company codes, periods, tables, and the authoritative source for each control total.
2. Completeness: compare COUNT(*) per table and per key range, source versus target, including filtered deletion-flag rows.
3. Uniqueness: check primary-key duplicates on the full key (MANDT plus document number, fiscal year, item) not a partial key.
4. Referential integrity: find orphans such as item rows without headers, or documents referencing missing material, vendor or customer masters.
5. Domain and format: valid dates (reject 00000000 unless allowed), currency codes, units of measure, leading-zero consistency, negative-sign handling.
6. Financial balance: per accounting document, debits equal credits (using the debit/credit indicator); totals per currency and period tie to the ledger.
7. Classify each failure by severity and root cause, assign an owner, and rerun after fixes.
8. Run read-only; keep SQL and results as evidence.

## Output
A validation report: rule list with SQL, pass/fail counts, exception samples with keys, control-total reconciliation, and an open-defects list.

## Verify
- Rules fail on a deliberately injected bad row, proving they can detect errors.
- Totals are compared per currency and period, not only as one grand sum.
- Exception counts after fixes decrease and reruns are reproducible.
