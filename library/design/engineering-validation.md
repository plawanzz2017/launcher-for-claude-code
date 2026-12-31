---
name: engineering-validation
group: engineering-cad-simulation
description: "Validate engineering results and designs: hand-calc cross-checks, mesh convergence, units and boundary conditions, margins, requirement traceability. Pick it before accepting a simulation or design."
keywords_th: ["ตรวจสอบผลวิศวกรรม", "ทวนสอบผลจำลอง", "ตรวจสอบผล FEA", "ตรวจสอบการคำนวณ", "ค่าความปลอดภัย", "เทียบผลทดสอบ", "ยืนยันแบบตามข้อกำหนด"]
keywords_en: ["verification and validation", "mesh convergence", "hand calculation check", "margin of safety", "test correlation", "requirements compliance", "sanity check", "design review"]
related: ["finite-element-analysis", "stress-analysis", "requirements-traceability", "test-plan"]
---
# engineering-validation

## When to use
- A simulation or calculation result must be accepted or challenged before it drives a design decision.
- Proving a design meets a written requirement with evidence and stated margins.
- Comparing analysis predictions with test or measured data.

## When NOT to use
- Running the primary structural simulation itself: use `finite-element-analysis`.
- Planning software test layers: use `test-plan`.

## Procedure
1. List the requirements being validated, each with an ID, acceptance limit, unit and source document. Separate verification (built right) from validation (right thing built).
2. Audit inputs: unit system, material properties and source, geometry revision, load magnitudes and directions, boundary conditions, contact and fastener idealizations.
3. Check equilibrium: sum of reactions equals applied loads and the mass or volume matches the CAD value.
4. Cross-check with an independent hand calculation or closed-form case (beam, plate, pressure vessel, Hertz contact) and require agreement within a stated band, for example 10 percent, justified by the model simplification.
5. For FEA, run a mesh convergence study with at least three refinement levels on the quantity of interest; exclude singularities (point loads, sharp re-entrant corners) from stress pass/fail.
6. Compute margin of safety MS = allowable / (applied x factor of safety) - 1 for each failure mode, and document the factor basis.
7. Compare to test data where available and record correlation error and the cause of the gap.
8. Record every deviation, assumption and open item, and state a verdict per requirement: pass, fail, or not demonstrated.

## Output
A validation report: requirement table with evidence and verdict, input audit, hand-calc comparison, convergence data, margins, and open items for expert sign-off.

## Verify
- Every requirement has a traceable piece of evidence, not an assertion.
- Reactions balance and converged results change by less than the stated threshold.
- Margins use the correct allowable (yield, ultimate, fatigue) for the failure mode.
