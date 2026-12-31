---
name: sap-bapi-integration
group: erp-sap-enterprise-systems
description: "Plan and test calls to SAP BAPIs: parameter structures, RETURN handling, commit/rollback and batching. Pick it when posting or reading SAP business objects through BAPIs."
keywords_th: ["เรียก BAPI", "BAPI SAP", "BAPI_TRANSACTION_COMMIT", "สร้างเอกสารผ่าน BAPI", "จัดการ RETURN", "ทดสอบ BAPI", "บันทึกข้อมูลเข้า SAP"]
keywords_en: ["BAPI call", "BAPIRET2", "BAPI_TRANSACTION_COMMIT", "SE37 test", "BAPI explorer", "BAPI_PO_CREATE1", "BAPI_ACC_DOCUMENT_POST"]
related: ["sap-rfc-integration", "sap-interface-design", "sap-master-data", "api-integration"]
---
# sap-bapi-integration

## When to use
- Creating or changing SAP objects (purchase order, sales order, accounting document, material) through a BAPI.
- Diagnosing a BAPI that returns errors or silently posts nothing.
- Designing batch posting with correct commit and rollback behavior.

## When NOT to use
- Choosing the overall integration pattern: use `sap-interface-design`.
- Setting up the RFC connection and authorizations: use `sap-rfc-integration`.

## Procedure
1. Identify the business object and candidate BAPI in the BAPI explorer (transaction BAPI) or SE37; confirm it is released and check its documentation in the target release.
2. List importing, tables and changing parameters; for create or change BAPIs that use paired structures, fill the value structure and its flag structure (X) for each changed field.
3. Normalize inputs: ALPHA zeros on keys, SAP date format, units of measure, amounts with currency.
4. Test in SE37 on DEV or QA first, using a TESTRUN parameter where the BAPI has one; never test against production.
5. Parse the RETURN table (BAPIRET2): treat TYPE E and A as failure and call BAPI_TRANSACTION_ROLLBACK; commit only when no E or A, using BAPI_TRANSACTION_COMMIT with WAIT set to X when the next step reads the result.
6. In batches, commit per document or small group, record the returned document number against the source row key, and make reruns skip already-posted keys.
7. Handle locks (enqueue errors) with bounded retry, not infinite loops.

## Output
A BAPI call spec: parameter mapping, flag structures, RETURN handling rules, commit/rollback logic, test cases with expected results, and a run log layout.

## Verify
- A forced error case leaves no partial document after rollback.
- Each posted document number is traceable to exactly one source row.
- Amounts and quantities in the created document equal the input totals.
