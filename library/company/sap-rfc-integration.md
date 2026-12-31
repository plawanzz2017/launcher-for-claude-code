---
name: sap-rfc-integration
group: erp-sap-enterprise-systems
description: "Set up and review RFC connectivity to SAP: SM59 destinations, SDK/connector use, S_RFC authorization, tRFC/qRFC and scoped network access. Pick it for RFC calls or connection errors."
keywords_th: ["เชื่อมต่อ RFC", "SM59", "สิทธิ์ S_RFC", "RFC_READ_TABLE", "tRFC qRFC", "เรียกฟังก์ชัน SAP", "RFC เชื่อมต่อไม่ได้"]
keywords_en: ["RFC destination", "SM59", "S_RFC authorization", "RFC_READ_TABLE limits", "NCo JCo PyRFC", "SAP gateway", "SM58 SMQ1"]
related: ["sap-bapi-integration", "sap-interface-design", "sap-data-extraction", "access-control-design"]
---
# sap-rfc-integration

## When to use
- Creating or debugging an RFC destination or an external client calling SAP function modules.
- Choosing how to read SAP data over RFC and judging whether RFC_READ_TABLE is adequate.
- Reviewing authorizations and network exposure of an RFC technical user.

## When NOT to use
- Business-object posting logic and RETURN handling: use `sap-bapi-integration`.
- Overall pattern selection across IDoc, OData and files: use `sap-interface-design`.

## Procedure
1. Confirm the connection type and direction (inbound to SAP or outbound via SM59), the SAP release, instance number, and the client library in use (NCo, JCo, PyRFC or node-rfc, with its SAP NW RFC SDK dependency; confirm versions).
2. Test the destination in SM59 (connection test, authorization test) and note the gateway and dispatcher ports, which follow the instance number pattern (33NN and 32NN; confirm for this system).
3. Request network access as specific port plus specific source IP or subnet; never open to Any and never disable a firewall to test.
4. Define a dedicated technical user of type System or Communication, and grant S_RFC limited to the exact function groups or names needed, plus the object authorizations the function itself checks; trace failures with SU53 and ST01.
5. For table reads, remember RFC_READ_TABLE limits (row width, unsupported types, size); prefer a purpose-built function module or BAPI for wide or large tables.
6. For asynchronous calls, use tRFC or qRFC and monitor SM58 and SMQ1/SMQ2; ensure the receiver is idempotent.
7. Keep credentials in a secret store, never in code, config examples or logs.

## Output
An RFC integration sheet: destination settings, client library choice, authorization matrix, firewall rule request (port, source), and a test log.

## Verify
- The technical user fails when calling a function outside its S_RFC scope.
- Connection test succeeds only from the approved source address.
- Large reads return full row counts, not silently truncated data.
