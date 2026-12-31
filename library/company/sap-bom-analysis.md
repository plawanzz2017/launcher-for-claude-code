---
name: sap-bom-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP bills of material: explode multi-level BOMs, quantity roll-up, status, validity, phantoms, where-used and recursion checks. Use for BOM structure and consistency questions."
keywords_th: ["วิเคราะห์ BOM SAP", "โครงสร้างผลิตภัณฑ์", "การกระจาย BOM", "ส่วนประกอบวัตถุดิบ", "where-used", "BOM หลายระดับ", "ตรวจสอบ BOM"]
keywords_en: ["BOM explosion", "MAST STKO STPO", "where-used list", "phantom assembly", "multilevel BOM", "component quantity rollup", "CS12"]
related: ["bom-validation", "bill-of-materials", "sap-routing-analysis", "sap-product-costing"]
---
# sap-bom-analysis

## When to use
- Flatten a finished-good BOM into total raw-material requirement per unit.
- Find BOMs with inactive status, expired validity, missing components or circular references.
- Run a where-used on a component before changing or blocking it.

## When NOT to use
- Generic BOM validation rules outside SAP tables: use `bom-validation`.
- Operation and work center data: use `sap-routing-analysis`.

## Procedure
1. Confirm release (ECC or S/4HANA), plant, BOM usage (STKO-STLAN) and key date.
2. Link material to BOM through MAST (MATNR, WERKS, STLAN, STLNR, STLAL); handle alternatives explicitly.
3. Read header STKO (base quantity BMENG, status STLST, validity DATUV) and items STPO via STAS; confirm item selection handling in the system.
4. Explode recursively on STPO-IDNRK; track the path and stop on a repeated material to detect recursion.
5. Cumulative quantity per level = parent cumulative x (MENGE / BMENG) x (1 + component scrap AUSCH / 100); add assembly scrap only after confirming how it is configured.
6. Treat phantom assemblies (special procurement key on the item or MARC) as pass-through; confirm the key values in the system.
7. Check items for missing material master in the plant, zero quantity, unit conversion gaps and costing relevancy (SANKA).
8. Cross-check a sample with CS12 (multi-level) and CS15 (where-used).

## Output
An exploded BOM table (level, component, cumulative quantity, unit, status, flags), an exception list, and a where-used list if requested.

## Verify
- Sample explosion totals equal CS12 results for the same key date.
- No component appears in its own path.
- All unit-of-measure conversions resolve with no silent default to 1.
