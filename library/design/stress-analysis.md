---
name: stress-analysis
group: engineering-cad-simulation
description: "Evaluate stress, deflection, safety factor and buckling in parts under load by hand calculation and FEA cross-check. Pick it for strength checks, fatigue screening and margin reports."
keywords_th: ["วิเคราะห์ความเค้น", "คำนวณ safety factor", "ตรวจ von mises", "คำนวณการโก่งงอ buckling", "ความล้าของชิ้นงาน", "stress concentration", "ตรวจความแข็งแรงชิ้นส่วน"]
keywords_en: ["von mises stress", "factor of safety", "stress concentration kt", "euler buckling", "fatigue s-n curve", "beam bending", "yield margin"]
related: ["finite-element-analysis", "structural-design", "machine-design", "thermal-simulation"]
---
# stress-analysis

## When to use
- Checking whether a bracket, shaft, plate or frame survives its design loads.
- Computing the safety factor against yield, ultimate, buckling or fatigue.
- Cross-checking FEA stress results against closed-form values.

## When NOT to use
- Setting up or meshing a general FE model: use `finite-element-analysis`.
- Temperature-field prediction: use `thermal-simulation`.

## Procedure
1. Collect the load cases (static, peak, cyclic), the load factors required by the governing code or standard (confirm which one applies), the material properties and the unit system.
2. Idealise the part (beam, plate, pressure vessel, shaft) and draw the free-body diagram. Find the reactions from equilibrium.
3. Compute the nominal stresses: axial σ = P/A, bending σ = Mc/I, torsion τ = Tr/J, transverse shear, and combine them at the critical point.
4. Apply stress concentration factors Kt for holes, fillets and notches from a cited chart.
5. Convert to an equivalent stress with von Mises, σv = √(σ₁² − σ₁σ₂ + σ₂²) for plane stress, for ductile material. Use a maximum-principal criterion for brittle material.
6. Compute the safety factor n = σ_allow / σ_applied. For slender members, check Euler buckling Pcr = π²EI/(KL)².
7. For cyclic loads, screen fatigue with the S-N curve or a Goodman line, applying surface and size factors.
8. If FEA is used, treat singularities at point loads and sharp corners as non-physical and read the stress away from them.

## Output
- A calculation sheet with the load cases, critical locations, stresses, safety factors and the governing criterion.
- A pass/fail table against the required factor.

## Verify
- Hand and FEA stresses at the same location agree within the expected tolerance.
- All units are consistent: N and mm give MPa.
- The governing failure mode is the one with the lowest margin.
