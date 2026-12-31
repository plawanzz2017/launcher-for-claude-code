---
name: parametric-modeling
group: engineering-cad-simulation
description: "Builds CAD models driven by named parameters, equations and design tables so size variants regenerate safely. Use when one model must serve many sizes or follow design rules."
keywords_th: ["โมเดลพารามิเตอร์", "ตัวแปรขับขนาด", "ตารางออกแบบ", "สมการในโมเดล", "ทำชิ้นงานหลายขนาด", "ความสัมพันธ์มิติ", "ปรับขนาดอัตโนมัติ"]
keywords_en: ["design table", "named parameters", "driven dimensions", "model families", "configurations", "regeneration failure", "design intent"]
related: ["3d-cad-modeling", "generative-design", "assembly-design", "design-for-manufacturing"]
---
# parametric-modeling

## When to use
- A part family (bolt lengths, flange sizes, brackets) must come from one master model and a table.
- A design rule, such as wall thickness = f(load) or hole pitch = k times diameter, must stay true when inputs change.
- An existing model breaks when a dimension is edited, and its design intent must be rebuilt.

## When NOT to use
- A single fixed part with no variants: use `3d-cad-modeling`.
- Algorithmic topology exploration: use `generative-design`.

## Procedure
1. Write the design intent: which inputs are free, which are derived, and the valid range of each (min, max, step), with units.
2. Name the parameters meaningfully (for example flange_od, wall_t) and group them as inputs or derived. Confirm the unit system once.
3. Express relations as equations, for example bolt_circle = od - 2*edge_dist, and avoid circular references.
4. Reference stable datums (origin planes, base sketches), not edges or faces that change when features are modified.
5. Add a design table or configuration set with one row per variant. Include a suppress/unsuppress control for optional features.
6. Regenerate at the minimum, nominal and maximum of each parameter, plus at least one extreme combination.
7. Add guards: a minimum-wall check, a hole-to-edge distance check, and a fillet-versus-wall check. Flag the variants that violate them.
8. Document the parameter list and the permitted ranges in the file or a readme.

## Output
A parametric model with a named parameter list, an equations/design table, a variant matrix with pass/fail per rebuild, and a note on the allowed ranges.

## Verify
- All table rows rebuild with no errors or lost references.
- The extreme-value variants keep a valid single solid and respect the guard checks.
- Changing one input changes only the intended dependent dimensions, and the units are consistent.
