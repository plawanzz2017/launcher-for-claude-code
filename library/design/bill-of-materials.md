---
name: bill-of-materials
group: engineering-cad-simulation
description: "Build and structure a bill of materials: indented BOM, part numbers, quantities, units, revisions, where-used. Pick it to create or clean an engineering BOM from a model or drawing."
keywords_th: ["บิลวัสดุ", "BOM", "รายการชิ้นส่วน", "โครงสร้างผลิตภัณฑ์", "รหัสชิ้นส่วน", "จำนวนต่อชุด", "รายการวัสดุประกอบ"]
keywords_en: ["indented BOM", "parts list", "part number", "where-used", "phantom assembly", "revision control", "EBOM", "MBOM"]
related: ["bom-validation", "assembly-design", "sap-bom-analysis", "material-requirements-planning"]
---
# bill-of-materials

## When to use
- Extracting a parts list from a CAD assembly or drawing set into a structured multi-level BOM.
- Converting an engineering BOM (EBOM) to a manufacturing BOM (MBOM) with phantom or purchased items.
- Consolidating duplicate part numbers or inconsistent units across a product family.

## When NOT to use
- Auditing an existing BOM for errors against rules: use `bom-validation`.
- Analyzing BOMs held in SAP tables: use `sap-bom-analysis`.

## Procedure
1. Fix the scope: top-level item, revision, effectivity, and whether the target is EBOM or MBOM.
2. Define columns: level, item number, part number, revision, description, quantity per parent, unit of measure, material or spec, make/buy, supplier or manufacturer part number, reference designators if electrical.
3. Build the hierarchy top-down. Each child appears under every parent that uses it; quantity is per one parent, not rolled up.
4. Apply numbering rules: one part number per unique form-fit-function item, no meaning-encoded duplicates, and a change of revision when fit or function changes.
5. Normalize units (each, mm, kg, m) and keep bulk items such as adhesive, sealant and paint with a stated quantity basis.
6. Roll up quantities to a flat purchase list by summing qty x parent qty over all paths; keep the indented version as the source.
7. Cross-check against the drawing balloons and the model's component count; list any missing or extra items.
8. Record assumptions and unresolved items (unknown supplier, unclear revision).

## Output
An indented BOM table plus a flattened roll-up list, with a short discrepancy log and the open items list. Spreadsheet-ready columns.

## Verify
- Every part number is unique per distinct item and appears with a single description and unit.
- Flat roll-up quantity equals the sum over all parent paths.
- Item count matches the drawing balloons or CAD component count.
