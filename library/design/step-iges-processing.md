---
name: step-iges-processing
group: engineering-cad-simulation
description: "Import, inspect, repair and convert STEP/IGES CAD exchange files, checking units, topology and assembly structure. Pick it when moving 3D solids between CAD or CAE systems."
keywords_th: ["แปลงไฟล์ step", "เปิดไฟล์ iges", "นำเข้าโมเดล cad", "แก้ไฟล์ step เสีย", "แปลง step เป็น stl", "ตรวจ assembly step", "หน่วยโมเดลผิด"]
keywords_en: ["step file import", "iges to step", "ap214 ap242", "brep healing", "assembly tree", "opencascade", "cad neutral format"]
related: ["cad-file-conversion", "3d-cad-modeling", "3d-mesh-repair", "parametric-modeling"]
defers_to: ["engineering-core"]
---
# step-iges-processing

## When to use
- A supplier sends STEP or IGES and the model must be loaded into your CAD or CAE tool.
- Imported surfaces have gaps, flipped faces or a solid that will not form.
- You need part lists, volumes, bounding boxes or a mesh export from a STEP assembly.

## When NOT to use
- The input is a triangle mesh (STL/OBJ) with holes: use `3d-mesh-repair`.
- The input is a 2D drawing: use `dxf-dwg-processing`.

## Procedure
1. Identify the format and schema: STEP AP203, AP214 or AP242 (check the FILE_SCHEMA line), or IGES (check the Global section).
2. Read the unit declaration (STEP length unit; IGES unit flag) and compare it with the expected size of the part.
3. List the assembly tree: products, instance transforms, duplicates and missing external references.
4. Check the entity types. IGES surfaces such as 128 (NURBS) and 144 (trimmed) often arrive unstitched.
5. Sew faces with a stated tolerance (name the value and units) and check that each shell is closed. Record the gap and tolerance values reported.
6. Compute volume, surface area and bounding box. Compare them with the source CAD or a drawing dimension.
7. Export to the target format and state what is lost (colours, PMI, history, parametrics).

## Output
- The converted or healed file, saved under a new name.
- A report covering the schema, units, assembly count, healing actions, tolerances used and the loss list.

## Verify
- Volume and bounding box match the source within the sewing tolerance.
- Every solid is closed and has positive volume. No free edges remain.
- A round-trip re-import produces the same part count and units.
