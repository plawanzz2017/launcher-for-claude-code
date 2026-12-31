---
name: cfd-simulation
group: engineering-cad-simulation
description: "Plan and review a CFD study: domain, mesh and y+, turbulence model, boundary conditions, solver settings and convergence. Pick it for fluid flow, drag or pressure-drop problems."
keywords_th: ["จำลองการไหล cfd", "คำนวณ pressure drop", "เลือก turbulence model", "ตั้งค่า boundary condition ของไหล", "ตรวจค่า y+", "หา drag coefficient", "ตรวจ residual ไม่ลู่เข้า"]
keywords_en: ["cfd setup", "k-omega sst", "y plus wall treatment", "reynolds number", "courant number", "openfoam fluent", "grid independence"]
related: ["thermal-simulation", "finite-element-analysis", "engineering-validation", "sensitivity-analysis"]
---
# cfd-simulation

## When to use
- Estimating pressure drop, drag, lift or flow distribution in a duct, pump, valve or around a body.
- Choosing turbulence modelling and mesh strategy for a new case.
- Diagnosing a run whose residuals stall, oscillate or diverge.

## When NOT to use
- Heat conduction in solids with no fluid flow: use `thermal-simulation`.
- Solid deformation or stress only: use `finite-element-analysis`.

## Procedure
1. Fix the fluid properties (ρ, μ, and cp, k if thermal) and the unit system. Compute Re = ρVL/μ to classify the regime (laminar, transitional, turbulent) and the Mach number to decide on compressibility.
2. Define the domain with enough inlet and outlet length, and mark the boundary types (velocity or mass-flow inlet, pressure outlet, wall, symmetry).
3. Choose the turbulence model (for example k-ω SST or k-ε) and the wall treatment. Estimate the first-cell height from the target y+ using a flat-plate skin-friction correlation.
4. Build the mesh with prism/inflation layers at walls and refinement in wakes. Check skewness and aspect ratio.
5. For transient runs, set Δt so that CFL = uΔt/Δx matches the solver's stability limit.
6. Monitor residuals plus physical quantities (force, outlet pressure) until they flatten. Check the global mass balance.
7. Run at least 3 mesh levels and report the grid-convergence error on the key output.

## Output
- A case setup sheet and a convergence history.
- Key results (ΔP, Cd, flow split) with the grid-convergence estimate and the stated assumptions.

## Verify
- The mass imbalance is a very small fraction of the inlet flow.
- y+ lies in the range required by the wall treatment.
- Results agree with an analytical or published benchmark within the expected error.
