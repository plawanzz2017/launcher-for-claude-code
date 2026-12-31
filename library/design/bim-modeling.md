---
name: bim-modeling
group: engineering-cad-simulation
description: "Builds and checks BIM models: element classification, levels, LOD/LOI, IFC export, clash detection and quantity takeoff. Use for coordinated building models."
keywords_th: ["สร้างโมเดล BIM", "แบบจำลองอาคาร", "ตรวจสอบการชนกัน", "ถอดปริมาณงาน", "ส่งออก IFC", "ระดับรายละเอียด LOD", "ประสานงานแบบ", "ข้อมูลองค์ประกอบอาคาร"]
keywords_en: ["IFC export", "clash detection", "LOD LOI", "quantity takeoff", "model coordination", "ISO 19650", "BIM execution plan", "Revit model"]
related: ["architectural-design", "structural-design", "cad-file-conversion", "3d-cad-modeling"]
---
# bim-modeling

## When to use
- Setting up a discipline model with levels, grids and classified elements.
- Running clash detection between architectural, structural and MEP models.
- Extracting quantities or exporting an IFC for a client or authority.

## When NOT to use
- Converting individual CAD files between formats: use `cad-file-conversion`.
- Early concept layouts without model data: use `architectural-design`.

## Procedure
1. Read the BIM execution plan or project requirements: authoring tool, LOD/LOI per stage, naming and classification system, coordinate origin and units; confirm anything missing, including the ISO 19650 workflow if it applies.
2. Set up shared coordinates, project north, levels and grids, and agree them across disciplines.
3. Model elements with the correct category, type and required properties (material, fire rating, system); avoid generic or in-place families where the plan forbids them.
4. Populate parameters and classification codes; check for blanks with a rule set or property audit.
5. Run clash detection with stated tolerances and hard versus soft clearance groups; triage clashes by owner and severity.
6. Extract quantities (area, volume, length, count) from the model schedule, noting what is excluded.
7. Export IFC (confirm schema version, e.g. IFC4) with the agreed mapping; reopen it in a separate viewer.
8. Log model assumptions and known gaps.

## Output
The model or its export, a clash report with owners and status, a quantity schedule, a parameter audit result and a model-issue log.

## Verify
- The IFC opens in an independent viewer with correct units, origin, levels and element counts.
- Quantities match an independent hand takeoff for at least one sample element group.
- No required property is empty, and every clash has an owner and a resolution status.
