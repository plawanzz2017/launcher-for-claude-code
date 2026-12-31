---
name: cad-file-conversion
group: engineering-cad-simulation
description: "Converts CAD files between formats (DWG, DXF, STEP, IGES, STL, IFC) while preserving units, geometry and layers, and verifies the result. Use for exchange between CAD systems."
keywords_th: ["แปลงไฟล์ CAD", "แปลง DWG เป็น DXF", "STEP IGES", "ไฟล์ STL", "หน่วยเพี้ยน", "เปิดไฟล์ไม่ได้", "แลกเปลี่ยนไฟล์แบบ", "สูญเสียเลเยอร์"]
keywords_en: ["DWG to DXF", "STEP export", "IGES import", "STL tessellation", "unit mismatch", "geometry healing", "layer mapping", "format interoperability"]
related: ["step-iges-processing", "dxf-dwg-processing", "3d-mesh-repair", "bim-modeling"]
---
# cad-file-conversion

## When to use
- Sending a model to a partner who uses a different CAD system or file format.
- Turning DWG drawings into DXF, or a solid model into STEP or STL for analysis or printing.
- Diagnosing a converted file that has wrong scale, missing layers or broken surfaces.

## When NOT to use
- Repairing holes and non-manifold mesh in depth: use `3d-mesh-repair`.
- Editing or drafting the drawing content itself: use `2d-cad-drafting`.

## Procedure
1. Record the source format and version, the target format and version, and the receiving software; confirm which STEP application protocol (e.g. AP203, AP214, AP242) or DWG/DXF release the recipient needs.
2. Make a copy of the source and note its baseline: units, bounding box, volume and surface area for solids, entity count and layer list for drawings.
3. Set units and the coordinate origin explicitly in the exporter; never rely on the default.
4. Choose the conversion path: a native exporter first, a neutral format next, a third-party translator last. For meshes, set chord and angular tolerance and record them.
5. Map layers, linetypes, colors, text styles and blocks; decide what to do with proxy entities, XREFs and unsupported features.
6. Convert, then reopen the result in a different application from the one that wrote it.
7. Heal or flag defects such as open shells, tiny gaps and duplicate faces; do not silently drop entities.
8. Write the conversion log with settings and losses.

## Output
The converted file, a conversion log (settings, tolerances, warnings), a before/after comparison table and a list of known losses.

## Verify
- The bounding box dimensions match the source in the same units, within the stated tolerance.
- Volume and surface area of solids, or entity counts per layer in drawings, match the baseline.
- The file opens in a second, independent viewer with no repair prompt and the expected layer structure.
