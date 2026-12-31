---
name: sap-table-discovery
group: erp-sap-enterprise-systems
description: "Find which SAP tables and fields hold a given business datum, and how to join them. Pick it when you know the screen or report value but not the table."
keywords_th: ["หาตาราง SAP", "ฟิลด์อยู่ตารางไหน", "ค้นหาตาราง", "ตารางเก็บข้อมูล", "join ตาราง SAP", "ดูโครงสร้างตาราง", "หาฟิลด์ SAP"]
keywords_en: ["find SAP table", "which table stores", "DD03L field search", "F1 technical info", "foreign key relation", "SE11 SE16N", "where-used list"]
related: ["sap-ecc-analysis", "sap-data-extraction", "sap-master-data", "data-mapping"]
---
# sap-table-discovery

## When to use
- A user sees a value on a screen (e.g. vendor payment terms) and needs the underlying table and field.
- You must build a join path between header and item tables for a new extract.
- A field name from a spec (e.g. BUKRS, ZTERM) must be located across tables and checked for text tables.

## When NOT to use
- The extraction itself must be built and run: use `sap-data-extraction`.
- Master data quality or ownership is the question: use `sap-master-data`.

## Procedure
1. Capture the screen, transaction code, field label and a sample value with its document number.
2. Use F1 > Technical Information to get the table-field and data element (ask the user to supply it if you lack system access).
3. Search by data element or field name in DD03L (fields) and DD02L/DD02T (table descriptions); note that domain-level search finds sibling fields.
4. Open the table definition (SE11) and read foreign keys and check tables to derive the join key (always include MANDT).
5. Identify the text table (usually suffix T, key includes SPRAS) and any change-document tables (CDHDR/CDPOS).
6. Confirm the table type: transparent, cluster (e.g. BSEG in ECC 6.0 is a cluster-style/ transparent per release, confirm) or pool, since this affects selection performance.
7. Validate with one known document: read the value from the table and compare with the screen.

## Output
A mapping table: business item, table, field, data element, key fields, text table, join condition, table type, and the validation document used.

## Verify
- The sample value read from the table equals the value on the screen.
- The join returns one row per expected key (no fan-out from missing keys such as POSNR or SPRAS).
- Table type and release-specific behavior were confirmed in the target system, not assumed.
