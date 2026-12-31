---
name: finite-element-analysis
group: engineering-cad-simulation
description: "Set up, run and review a finite element model: geometry, mesh, materials, loads, constraints and convergence. Pick it for general structural or multiphysics FEA planning."
keywords_th: ["วิเคราะห์ไฟไนต์เอลิเมนต์", "ตั้งค่า fea", "สร้าง mesh สำหรับ fea", "กำหนด boundary condition", "ทดสอบ mesh convergence", "ตรวจผล fea", "เลือกชนิด element"]
keywords_en: ["fea setup", "mesh convergence study", "boundary conditions", "element type selection", "calculix abaqus ansys", "modal analysis", "linear static"]
related: ["stress-analysis", "thermal-simulation", "motion-simulation", "engineering-validation"]
---
# finite-element-analysis

## When to use
- Planning an FEA study from CAD and requirements, including the choice of analysis type.
- Reviewing someone else's FEA model for mesh, constraints and material errors.
- Running a mesh-convergence or modal study and interpreting the outputs.

## When NOT to use
- The goal is only a stress margin or hand-calc check from loads: use `stress-analysis`.
- The problem is mainly temperature fields: use `thermal-simulation`.

## Procedure
1. Fix the unit system (for example mm-N-MPa-tonne) and record it. Mixed units are the most common cause of wrong results.
2. Pick the analysis type: linear static, modal, buckling, nonlinear (contact, plasticity, large deformation) or transient. Justify the choice.
3. Simplify the geometry: remove features smaller than the mesh target, and use symmetry or shell/beam idealisation where valid.
4. Assign the material (E, ν, ρ, yield and any temperature dependence). Cite the source data.
5. Apply constraints that remove rigid-body motion without over-constraining, and place loads so they are not point-loaded on stress hot spots.
6. Mesh with an element order suited to the problem, refining at fillets and load paths. Run at least 3 mesh sizes and compare the key result.
7. Check reaction forces against the applied load, and strain energy or mass against hand values.
8. State the assumptions and limits.

## Output
- A model summary: units, materials, loads, constraints, mesh statistics.
- A convergence table.
- Result plots and an assumptions list.

## Verify
- Reaction forces sum to the applied loads within a small tolerance.
- The key result changes less than the agreed percentage between the two finest meshes.
- A simple hand calculation agrees with the model to the expected order of magnitude.
