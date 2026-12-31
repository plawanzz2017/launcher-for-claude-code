---
name: sap-master-data
group: erp-sap-enterprise-systems
description: "Profile and validate SAP master data (material, vendor, customer) across org levels, with rules, orphan checks and counts. Pick it for master data quality or mapping work."
keywords_th: ["ข้อมูลหลัก SAP", "master data วัสดุ", "ข้อมูลหลักผู้ขาย", "ข้อมูลหลักลูกค้า", "ตรวจข้อมูลซ้ำ", "รหัสวัสดุ MATNR", "ตรวจสอบ master"]
keywords_en: ["material master", "vendor master", "customer master", "MARA MARC", "LFA1 KNA1", "duplicate master records", "org level data"]
related: ["sap-table-discovery", "data-profiling", "data-cleansing", "erp-data-validation"]
---
# sap-master-data

## When to use
- Profiling material, vendor or customer master across plant, company code and sales org levels before a migration or clean-up.
- Defining mandatory-field, duplicate and deletion-flag rules for a master object.
- Tracing a transaction field (for example a PO item material) back to its master record.

## When NOT to use
- Table names are unknown and must be found first: use `sap-table-discovery`.
- Generic non-SAP cleaning of a flat file: use `data-cleansing`.

## Procedure
1. Confirm the system (ECC or S/4), the client (MANDT) and which org levels apply: company code, plant, sales org, purchasing org.
2. Map each object to its tables and confirm them in the actual system: material MARA (general), MARC (plant), MARD (storage location), MBEW (valuation), MAKT (text, by SPRAS); vendor LFA1/LFB1/LFM1; customer KNA1/KNB1/KNVV.
3. Fix join keys as MANDT plus object number, and normalize leading zeros (ALPHA conversion exit) on MATNR, LIFNR and KUNNR before comparing.
4. Write rules: mandatory fields, deletion flag LVORM, material type MTART, base unit MEINS, valid-from dates, tax number format.
5. Profile: counts per org level, orphans (MARC without MARA, LFB1 without LFA1), duplicates by normalized name plus tax ID.
6. Cross-check usage: EKPO or VBAP rows whose MATNR is absent from MARA, and masters flagged for deletion that still have open documents.
7. Run read-only queries only, record counts and limits.

## Output
A master data profile: table and field map, rule list with owners, exception list with keys, count reconciliation per org level, and a constraints note.

## Verify
- Orphan counts are zero or each is explained.
- Row counts per MANDT match the source extract.
- Key formatting (leading zeros) is identical on both sides of every join.
