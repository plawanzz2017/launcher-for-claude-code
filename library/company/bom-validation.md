---
name: bom-validation
group: manufacturing-supply-chain
description: "Validates multi-level BOMs for structure, quantity, unit-of-measure and effectivity errors before use in MRP or costing. Use before releasing or migrating a BOM."
keywords_th: ["ตรวจสอบ BOM", "ตรวจ BOM", "โครงสร้างผลิตภัณฑ์", "ชิ้นส่วนไม่ครบ", "หน่วยนับผิด", "BOM ซ้ำซ้อน", "ตรวจสอบสูตรการผลิต"]
keywords_en: ["BOM check", "BOM explosion", "circular reference", "orphan component", "UoM mismatch", "phantom assembly", "BOM effectivity", "scrap percentage"]
related: ["bill-of-materials", "sap-bom-analysis", "data-validation", "material-requirements-planning"]
---
# bom-validation

## When to use
- A new or engineering-changed BOM is about to be released to production or MRP.
- Material shortages or cost variances suggest wrong component quantities.
- A BOM extract is being migrated between ERP systems and must be checked for integrity.

## When NOT to use
- Building the BOM from drawings or specs: use `bill-of-materials`.
- Analyzing SAP BOM tables and usage reports: use `sap-bom-analysis`.

## Procedure
1. Load header and item data: parent, component, quantity, base quantity, UoM, scrap %, valid-from/to, alternative, item category. If the source is SAP, confirm the actual table names with the user first.
2. Explode every parent to the lowest level and detect cycles (a component appearing among its own ancestors).
3. Find orphans: components with no material master, no parent, or that are obsolete or blocked.
4. Check UoM: each component quantity must convert to the stock UoM; flag quantities that differ by orders of magnitude from sibling BOMs.
5. Check effectivity: overlapping validity dates for one parent and alternative, gaps, and components valid after their parent ends.
6. Verify phantom items and alternates: no phantom with its own stock or procurement, each alternate has a selection rule.
7. Compare routing operations with BOM component assignments; every component should be issued at an existing operation.
8. Classify findings as blocker, warning or info.

## Output
A findings table (parent, component, rule, severity, suggested fix) plus a summary count by rule and a pass/fail release recommendation.

## Verify
- Explosion of three sampled parents matches the engineering drawing by hand.
- Cycle check returns zero on a known-good BOM and catches a deliberately injected loop.
- Counts of findings plus clean lines equal the total rows loaded.
