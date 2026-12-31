---
name: generative-design
group: engineering-cad-simulation
description: "Topology optimization and generative design setup: design space, load cases, volume fraction, manufacturing constraints, then re-validation. Pick it to lighten a part or explore layouts."
keywords_th: ["เจเนอเรทีฟดีไซน์", "ออกแบบลดน้ำหนัก", "topology optimization", "ลดน้ำหนักชิ้นส่วน", "โครงสร้างน้ำหนักเบา", "พิมพ์ 3 มิติโลหะ", "เพิ่มประสิทธิภาพโครงสร้าง"]
keywords_en: ["topology optimization", "SIMP", "lightweighting", "design space", "volume fraction", "additive manufacturing", "load cases", "lattice"]
related: ["finite-element-analysis", "stress-analysis", "mechanical-design", "design-for-manufacturing"]
---
# generative-design

## When to use
- Reducing mass of a bracket, housing or mount while keeping stiffness or stress under limit.
- Exploring several load-path layouts for a part before committing to a CAD design.
- Preparing a part for additive manufacturing or casting where organic shapes are acceptable.

## When NOT to use
- Checking an existing design's stress or deflection only: use `finite-element-analysis`.
- Detailed manual modeling of a conventional machined part: use `3d-cad-modeling`.

## Procedure
1. Collect objective (minimize compliance or mass), constraints (max von Mises stress, displacement, first natural frequency) and units. Confirm material data: E, nu, density, yield or fatigue allowable.
2. Define the design space and non-design (preserved) regions: bolt holes, mating faces, seal grooves, clearance envelopes.
3. Define every load case with magnitude, direction, application area and safety factor. Include the worst combined case, not only the nominal one. Apply constraints without over-fixing (avoid artificial stress hot spots).
4. Set manufacturing constraints for the chosen process: minimum member size, symmetry, draw direction for casting or milling, overhang angle and support limits for AM. Confirm the numbers with the process vendor.
5. Choose target volume fraction and run. For density methods (SIMP) note the penalization setting and filter radius, which must exceed several element sizes to avoid checkerboarding.
6. Reconstruct the result as smooth CAD or mesh, remove thin members below the process minimum, and keep a record of the interpretation changes.
7. Re-run linear static FEA on the reconstructed geometry with a mesh convergence check, and compare stress and displacement to the optimizer's prediction.
8. Compare candidates by mass, margin of safety, and cost to make.

## Output
A study definition (space, loads, constraints, material), candidate comparison table, chosen geometry description, FEA re-validation results, and the assumptions and process limits to confirm.

## Verify
- Reaction forces equal the applied loads in every load case.
- Validation stress on the reconstructed part stays within allowable with the stated safety factor.
- The final shape meets minimum feature size and overhang or draw-direction limits.
