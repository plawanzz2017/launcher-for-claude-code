---
name: sap-interface-design
group: erp-sap-enterprise-systems
description: "Specify an SAP interface: pattern choice (IDoc, RFC/BAPI, OData, file), payload mapping, error handling, monitoring and reconciliation. Pick it for designing integrations."
keywords_th: ["ออกแบบอินเทอร์เฟซ SAP", "IDoc", "เชื่อมต่อระบบ SAP", "สเปคอินเทอร์เฟซ", "การจัดการ error", "ALE", "ผังข้อมูลเชื่อมต่อ"]
keywords_en: ["SAP interface specification", "IDoc ALE", "OData service", "middleware CPI PI", "idempotent retry", "interface error handling", "integration design"]
related: ["sap-bapi-integration", "sap-rfc-integration", "api-design", "api-integration"]
---
# sap-interface-design

## When to use
- Choosing between IDoc/ALE, RFC/BAPI, OData or file exchange for a new SAP integration.
- Writing the interface spec: direction, trigger, frequency, volume, field mapping.
- Defining error handling, retry and monitoring for an existing interface.

## When NOT to use
- Calling a specific BAPI correctly: use `sap-bapi-integration`.
- Connection and authorization setup for RFC: use `sap-rfc-integration`.

## Procedure
1. Capture the business event, sender and receiver systems, direction, trigger (event, schedule, user), peak and daily volume, and latency need.
2. Confirm what the landscape offers: SAP release, middleware (PI/PO, CPI or none), gateway for OData, and which message types exist (for example MATMAS, DEBMAS, CREMAS, ORDERS, INVOIC).
3. Choose the pattern with a stated reason: IDoc for asynchronous master or document replication, BAPI/RFC for synchronous validated posting, OData or REST for external consumers, file only when nothing else is available.
4. Write the field mapping table: source field, target field, conversion (ALPHA zeros, unit, date format, currency scale), mandatory flag, default.
5. Define the business key and idempotency rule so a retry cannot post twice.
6. Define error paths: validation failure, locked object, target down; where errors land (for example WE02/WE05 and BD87 for IDocs, SM58 for tRFC) and who reprocesses.
7. Define reconciliation: count and amount control totals per run, compared on both sides.
8. Specify a technical user with least-privilege authorization and no shared credentials in the spec.

## Output
An interface specification: pattern decision with rationale, mapping table, error and retry matrix, monitoring plan, control-total reconciliation, and open items.

## Verify
- Every mandatory target field has a source or default.
- A duplicate message produces no second posting.
- Control totals can be computed independently on both sides.
