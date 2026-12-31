---
name: sap-data-extraction
group: erp-sap-enterprise-systems
description: "Plan and run controlled extraction of SAP data (tables, queries, RFC, flat files) with filters, row counts and control totals. Pick it when data must leave SAP for analysis or loading."
keywords_th: ["ดึงข้อมูล SAP", "export ข้อมูล SAP", "extract SAP", "ดึงตาราง SAP", "ข้อมูลออกจาก SAP", "ชุดข้อมูลจาก SAP", "ดึงข้อมูลจำนวนมาก"]
keywords_en: ["SAP extract", "table download", "SE16N export", "RFC_READ_TABLE limits", "delta extraction", "control totals", "flat file extract"]
related: ["sap-table-discovery", "sap-rfc-integration", "etl-pipeline"]
---
# sap-data-extraction

## When to use
- Finance needs a year of line items (BSEG/BKPF) extracted for offline analysis.
- A one-time or recurring pull from MARA/MARC/MBEW is required for a downstream database.
- An existing extract returns different counts than SAP and must be rebuilt with controls.

## When NOT to use
- You only need to identify tables or fields: use `sap-table-discovery`.

## Procedure
1. Define the dataset: tables, fields, company codes, date range (BUDAT/CPUDT), and the business purpose; confirm the user is authorized for this data.
2. Choose the method: standard report or SE16N export for small sets, custom report or SAP Query for large sets, RFC only if its width limit (RFC_READ_TABLE caps row width; confirm) is not a problem.
3. Exclude or mask sensitive fields (bank data, personal data) unless explicitly required.
4. Run in background (SM37) for large volumes, splitting by period or key range; avoid dialog timeouts.
5. Preserve data types: keep leading zeros in MATNR/LIFNR/KUNNR, sign of amounts (SHKZG), currency decimals (TCURX), and date format.
6. Capture control totals: row count and sum of amount per period at source.
7. Load the file and compare counts and sums to the source controls; document variances.

## Output
Extract files with a manifest: query/program used, parameters, timestamp, row counts, control totals per period, field list with types, and known exclusions.

## Verify
- Row count and amount sums match the SAP-side controls per period.
- Leading zeros, debit/credit signs and currency decimals survive the file round trip.
- No sensitive fields or credentials appear in the files or manifest.
