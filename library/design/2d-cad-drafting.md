---
name: 2d-cad-drafting
group: engineering-cad-simulation
description: "Produces dimensioned 2D engineering drawings with correct views, layers, tolerances and title block. Use when a part or layout needs a manufacturable drawing or DXF/DWG."
keywords_th: ["เขียนแบบ 2D", "แบบวิศวกรรม", "เขียนแบบ AutoCAD", "ใส่ขนาดและพิกัดความเผื่อ", "ภาพฉาย", "ไตเติ้ลบล็อก", "แบบสั่งผลิต"]
keywords_en: ["engineering drawing", "orthographic projection", "dimensioning", "title block", "DXF layers", "GD&T callout", "shop drawing"]
related: ["technical-drawing", "dxf-dwg-processing", "tolerance-analysis", "cad-file-conversion"]
---
# 2d-cad-drafting

## When to use
- A machined or fabricated part needs a dimensioned drawing for a workshop or supplier quote.
- A plant or panel layout must be drafted in 2D with layers, scale and a title block.
- A hand sketch or legacy drawing must be redrawn and checked against a drawing standard.

## When NOT to use
- Solid or surface models are needed: use `3d-cad-modeling`.
- Only converting or batch-editing existing DXF/DWG files: use `dxf-dwg-processing`.

## Procedure
1. Confirm the drawing standard (ISO or ASME, for example ISO 128 line types, ISO 129-1 or ASME Y14.5 dimensioning), the projection method (first or third angle), units and sheet size. Do not assume.
2. Set up the sheet: scale, title block fields (part number, revision, material, general tolerance, surface finish), and layers for outline, hidden, centre, dimension and notes.
3. Choose the minimum views that fully define the part; add sections and details for internal features.
4. Dimension each feature once, from functional datums, avoiding closed chains. Mark tolerances, fits (ISO 286 designations) and GD&T only where function needs it.
5. Add notes: material specification, heat treatment, coating, deburring, and edge break.
6. Check geometry: line weights, centre marks, text height, no overlapping dimensions, and that the DXF/DWG insertion units are correct.
7. Cross-check with the source: overall size equals the sum of the partial dimensions, and hole patterns match the mating part.
8. Export PDF and DXF/DWG, and record the revision.

## Output
A drawing file (DWG/DXF plus PDF) with title block, views, dimensions, tolerances and notes, and a short list of assumptions and open questions to confirm.

## Verify
- The standard, units and projection symbol match the stated requirements.
- Dimension chains sum to overall sizes, and no feature is over- or under-dimensioned.
- Plotting a known dimension at the stated scale measures correctly.
