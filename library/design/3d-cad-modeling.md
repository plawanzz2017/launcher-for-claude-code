---
name: 3d-cad-modeling
group: engineering-cad-simulation
description: "Creates solid 3D CAD models from sketches and features with correct units, valid geometry and mass properties. Use when a part needs a model for review, drawing, analysis or export."
keywords_th: ["สร้างโมเดล 3D", "ขึ้นรูปชิ้นงาน 3D", "โมเดล CAD", "SolidWorks", "ส่งออกไฟล์ STEP", "คุณสมบัติมวล", "แบบจำลองชิ้นส่วน"]
keywords_en: ["solid modeling", "feature tree", "sketch constraints", "STEP export", "mass properties", "extrude revolve fillet", "part model"]
related: ["parametric-modeling", "assembly-design", "step-iges-processing", "3d-mesh-repair"]
---
# 3d-cad-modeling

## When to use
- A new part must be modelled from a drawing, sketch or specification.
- A model must carry correct mass, volume and centre of gravity for analysis or shipping.
- A solid must be exported to STEP or STL for a supplier, a simulation tool or printing.

## When NOT to use
- Dimensions must be driven by tables or formulas: use `parametric-modeling`.
- Repairing a scanned or broken mesh: use `3d-mesh-repair`.

## Procedure
1. Confirm units, the coordinate system and the origin, the material and density, and the intended downstream use (drawing, FEA, printing, CNC).
2. Choose the base feature and the sketch plane. Place the origin on a functional datum or symmetry plane.
3. Draw sketches fully constrained (zero degrees of freedom). Avoid dangling or over-defined relations.
4. Build features in a logical order: base, major cuts, then holes, fillets and chamfers last. Name important features.
5. Check geometry validity: a single closed solid, no zero-thickness faces, no self-intersections, and fillet radii below the local wall thickness.
6. Assign material and read mass properties. Compare volume multiplied by density with any known weight.
7. Compare critical dimensions with the source using a measure tool, including hole positions.
8. Export to the agreed neutral format (confirm the STEP application protocol or STL resolution with the receiver).

## Output
The native model file, a neutral export, a mass-properties summary (volume, mass, centre of gravity), and a list of assumptions and modelling simplifications.

## Verify
- Every sketch reports fully defined, and the model rebuilds without errors.
- Measured key dimensions match the source in the stated units.
- Mass equals volume times density, and the solid is closed with no invalid-geometry warnings.
