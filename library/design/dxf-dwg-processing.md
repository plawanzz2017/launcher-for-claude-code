---
name: dxf-dwg-processing
group: engineering-cad-simulation
description: "Read, clean, convert and extract geometry from DXF/DWG drawings with unit, layer and entity checks. Pick it for batch edits, data extraction or exporting 2D drawings."
keywords_th: ["แปลงไฟล์ dwg", "อ่านไฟล์ dxf", "ดึงข้อมูลจากแบบ autocad", "จัดการ layer แบบ", "แปลง dwg เป็น dxf", "นับวัตถุในแบบ", "เขียนสคริปต์แก้ไฟล์ cad"]
keywords_en: ["dxf parser", "dwg to dxf", "autocad layers", "block attributes extraction", "ezdxf script", "modelspace entities", "insunits"]
related: ["2d-cad-drafting", "cad-file-conversion", "technical-drawing", "coordinate-transformation"]
defers_to: ["engineering-core"]
---
# dxf-dwg-processing

## When to use
- Extract lengths, areas, block attributes or text from a DXF/DWG into a spreadsheet or database.
- Batch-rename layers, purge unused blocks or merge several drawings into one.
- Convert DWG to DXF (or between DXF versions) for a downstream CAM, nesting or GIS tool.

## When NOT to use
- Drawing a new part or sheet from scratch: use `2d-cad-drafting`.
- Converting 3D solids between formats: use `step-iges-processing`.

## Procedure
1. Confirm the file's DXF/DWG version (`$ACADVER`) and the target version; DWG is proprietary, so name the converter you will use and confirm it is available.
2. Read the header: `$INSUNITS` and `$MEASUREMENT`. If units are unset, ask the user rather than guessing.
3. Inventory the layers, linetypes, blocks, XREFs and entity counts by type (LINE, LWPOLYLINE, ARC, CIRCLE, SPLINE, HATCH, INSERT, TEXT/MTEXT, DIMENSION).
4. Separate modelspace from paperspace and note layout scale factors. Resolve nested INSERT transforms (scale, rotation, OCS extrusion) before using coordinates.
5. Apply the requested edit on a copy of the file. Never overwrite the source.
6. Flatten or tessellate splines and bulge arcs with a stated tolerance if the target needs polylines.
7. Re-open the output with a second reader and compare entity counts and the bounding box with the source.

## Output
- The processed DXF/DWG file, saved under a new name.
- A CSV or JSON of the extracted entities.
- A short report listing the units, version, layers touched and anything dropped or approximated.

## Verify
- The bounding box and a known reference dimension match the source, in the same units.
- Entity counts per type match the source, except where changes were intended.
- The output opens in an independent viewer without audit or recover errors.
