---
name: sap-ecc-analysis
group: erp-sap-enterprise-systems
description: "Analyze an SAP ECC system end to end: modules, tables, fields, org structure and business rules, with reconciliation. Pick it for general ECC questions not tied to one module."
keywords_th: ["วิเคราะห์ SAP ECC", "ระบบ ECC", "โครงสร้าง SAP", "ตาราง SAP", "กระทบยอด SAP", "business rule SAP", "โมดูล SAP"]
keywords_en: ["SAP ECC 6.0", "ECC landscape", "org structure mapping", "SE16 SE11 lookup", "client and company code", "ERP reconciliation", "enhancement package"]
related: ["sap-table-discovery", "sap-data-extraction", "sap-master-data", "erp-process-mapping"]
---
# sap-ecc-analysis

## When to use
- A user asks how a business process (e.g. procure-to-pay) is represented across ECC modules, tables and org units (client, company code, plant, sales org).
- You must document an ECC system's data model and business rules before a migration or interface project.
- Numbers from an ECC report disagree with another source and you need to trace which tables and rules explain the gap.

## When NOT to use
- Module-specific depth is needed: use `sap-fi-analysis`, `sap-co-analysis`, `sap-mm-analysis` or `sap-sd-analysis`.
- The task is only finding which table holds a field: use `sap-table-discovery`.

## Procedure
1. Record scope: ECC release and enhancement package (confirm with the user), client, company codes, fiscal year variant, plants.
2. List modules involved and their key tables (e.g. BKPF/BSEG, EKKO/EKPO, VBAK/VBAP, MARA/MARC) by checking DD02L/DD03L or SE11 definitions rather than memory.
3. Identify master vs transaction data and the keys that join them (MANDT, BUKRS, WERKS, MATNR, LIFNR, KUNNR).
4. Capture business rules from customizing (IMG/SPRO, T-tables) and note which are config versus custom ABAP.
5. Run the extraction or query with explicit client, date and organizational filters; log row counts.
6. Reconcile totals against a standard SAP report (e.g. FBL3N, MB51, VA05) and explain each difference.
7. Record limitations: authorization gaps, archived data, cluster/pool tables, custom Z objects.

## Output
A written analysis containing a data-flow diagram (Mermaid or table), a table/field dictionary with join keys, a list of business rules with source (config or code), a reconciliation table, and a limitations list.

## Verify
- Row counts and control totals match a standard SAP report for the same filters.
- Every join includes MANDT and the org key, so no cross-client or cross-company duplication.
- Authorization checks (e.g. S_TCODE, S_TABU_DIS) used for access are noted, and gaps are not silently treated as zero data.
