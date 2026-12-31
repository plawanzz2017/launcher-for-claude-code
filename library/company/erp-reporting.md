---
name: erp-reporting
group: erp-sap-enterprise-systems
description: "Builds ERP/SAP reports from module tables with documented business rules and a reconciliation to a system control total. Use when numbers must tie to the ledger or stock list."
keywords_th: ["รายงาน ERP", "รายงาน SAP", "ดึงข้อมูลจากตาราง SAP", "กระทบยอดรายงาน", "รายงานยอดคงเหลือ GL", "รายงานสต็อก SAP", "ตัวเลขไม่ตรงกับระบบ"]
keywords_en: ["SAP report", "ERP report logic", "BKPF BSEG ACDOCA", "control total", "open items report", "S/4HANA reporting", "ECC report"]
related: ["erp-data-validation", "erp-process-mapping", "sap-gl-reconciliation", "spreadsheet-reporting"]
---
# erp-reporting

## When to use
- A finance lead needs a GL balance or open-items report from SAP/ERP tables, and it must tie to the ledger.
- A stock or purchasing report must join master and transaction data (for example MARA/MARD or EKKO/EKPO) with correct filters.
- An existing ERP report shows numbers users dispute, and its logic must be documented and traced.

## When NOT to use
- Pure data-quality rules on ERP records: use `erp-data-validation`.
- Mapping end-to-end ERP processes rather than a report: use `erp-process-mapping`.

## Procedure
1. Confirm the system and release (ECC vs S/4HANA), client (MANDT), company code (BUKRS), fiscal year variant, currency and period. Do not assume table names until confirmed.
2. List source tables and keys, such as BKPF/BSEG or ACDOCA for postings, MARA/MARC/MARD for materials, EKKO/EKPO for purchasing, VBAK/VBAP for sales. Confirm each exists in this system.
3. Write the business rules explicitly: document types, posting status, reversals, cancelled items, unit-of-measure and currency conversion (with the exchange rate type confirmed).
4. Build the extract as a parameterised query. Filter on client and company code and join on keys, never on text descriptions.
5. Aggregate, then compare with a control total from a standard system report (trial balance or stock list) at a fixed date.
6. Explain every difference: timing, reversals, parked documents, authorisation gaps. The unexplained residual must be zero or documented.
7. Run as the intended role and confirm users see only their permitted company codes and plants.
8. Record assumptions, limits and refresh schedule.

## Output
A report definition (source tables, join keys, filters, rules), the query or extract, the result set, and a reconciliation table (report total, system total, explained differences, residual).

## Verify
- Report total equals the system control total, or each difference is itemised.
- Row counts after each join match expectations, with no fan-out duplicates from one-to-many joins.
- A restricted-role test shows only authorised organisational units.
