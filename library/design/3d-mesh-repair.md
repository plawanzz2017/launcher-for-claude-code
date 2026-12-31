---
name: 3d-mesh-repair
group: engineering-cad-simulation
description: "Diagnose and fix triangle meshes (STL/OBJ/PLY): holes, non-manifold edges, flipped normals, self-intersections. Pick it to make meshes watertight for printing or FEA."
keywords_th: ["ซ่อม mesh", "แก้รูใน stl", "mesh ไม่ watertight", "แก้ normal กลับด้าน", "เตรียมไฟล์ 3d print", "ลดจำนวน triangle", "non-manifold"]
keywords_en: ["watertight mesh", "non-manifold edges", "hole filling", "stl repair", "self-intersection", "decimation", "remesh"]
related: ["step-iges-processing", "3d-cad-modeling", "finite-element-analysis", "cad-file-conversion"]
defers_to: ["engineering-core"]
---
# 3d-mesh-repair

## When to use
- An STL fails slicer or boolean checks because of holes or non-manifold edges.
- A scanned or exported mesh needs cleaning before FEA/CFD meshing.
- A huge mesh must be decimated while keeping its shape within a stated deviation.

## When NOT to use
- The source is a clean B-rep (STEP/IGES) that only needs conversion: use `step-iges-processing`.
- You are building a new solid model: use `3d-cad-modeling`.

## Procedure
1. Record the baseline: vertex, edge and face counts, units, bounding box and volume (signed).
2. Detect defects: boundary edges (used by 1 face), non-manifold edges (3 or more faces), duplicate vertices, degenerate or zero-area triangles, isolated components, self-intersections.
3. Weld vertices with a tolerance stated in model units. Remove degenerate faces first.
4. Make the winding consistent and orient normals outward. A negative signed volume means inverted normals.
5. Fill holes with a limit on boundary length, and flag large holes for manual review instead of auto-filling.
6. Resolve self-intersections and tiny shells. Keep only the components the user wants.
7. Decimate or remesh only if asked. Measure the Hausdorff distance to the original and report it.
8. Check the closed-mesh relation for each genus-0 component (V − E + F = 2) and that every edge is shared by exactly 2 faces.

## Output
- The repaired mesh file, saved under a new name.
- A before/after defect table with the operations and tolerances applied.

## Verify
- Zero boundary and non-manifold edges remain, and the signed volume is positive.
- Volume change and Hausdorff deviation are within the stated limit.
- The result loads in an independent slicer or mesher without repair prompts.
