---
name: technical-drawing
group: engineering-cad-simulation
description: "Create or review engineering drawings: views, projection, dimensioning, GD&T, title block, notes per ISO 128 or ASME Y14. Pick it to prepare a manufacturing-ready drawing."
keywords_th: ["เขียนแบบวิศวกรรม", "แบบสั่งผลิต", "การกำหนดขนาด", "มุมมองภาพ", "ตารางชื่อแบบ", "มาตรฐาน ISO 128", "แบบ 2 มิติ", "ตรวจแบบ"]
keywords_en: ["engineering drawing", "dimensioning", "title block", "first angle projection", "GD&T callout", "ISO 128", "ASME Y14.5", "section view"]
related: ["2d-cad-drafting", "dxf-dwg-processing", "tolerance-analysis", "mechanical-design"]
---
# technical-drawing

## When to use
- Turning a 3D model into a part or assembly drawing for machining, fabrication or inspection.
- Reviewing a received drawing for missing dimensions, ambiguous datums or inconsistent notes.
- Choosing which views, sections and GD&T callouts best define a feature.

## When NOT to use
- Converting or batch processing DWG/DXF files: use `dxf-dwg-processing`.
- Deciding tolerance values by stack-up: use `tolerance-analysis`.

## Procedure
1. Confirm the governing standard (ISO 128/ISO 129-1 or ASME Y14.2/Y14.5), sheet size, scale, unit and projection method (first angle or third angle). Show the projection symbol.
2. Select the fewest views that fully define the part; add sections, details and auxiliary views for hidden or angled features.
3. Establish datums from function and assembly, not from convenience; order them primary, secondary, tertiary.
4. Dimension each feature once, avoid redundant chains and reference dimensions in parentheses; place dimensions on the view where the feature is visible, outside the part.
5. Add tolerances: general tolerance block (for example ISO 2768 class, confirm), plus explicit limits or fits and GD&T frames on functional features.
6. Add surface finish, thread callouts, material, heat treatment, coating and edge-break notes.
7. Fill the title block: part number, revision, title, material, units, scale, projection, drawn/approved, and a revision table.
8. Run a completeness check: every feature on the model is either dimensioned or defined by the model reference.

## Output
A drawing definition or finished drawing (PDF/DXF/native) with view list, dimension scheme, tolerance and note list, and a review checklist result.

## Verify
- No feature is over-dimensioned or left undefined, and each dimension appears once.
- GD&T frames reference datums that exist and are ordered correctly.
- Title block revision, unit and projection symbol match the model and the BOM.
