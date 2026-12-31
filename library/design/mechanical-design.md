---
name: mechanical-design
group: engineering-cad-simulation
description: "Sizes and specifies mechanical components using load cases, safety factors, fits and standard parts. Use when a part or joint must be designed to carry stated loads."
keywords_th: ["ออกแบบเครื่องกล", "คำนวณความแข็งแรง", "ค่าความปลอดภัย", "ออกแบบเพลา", "คำนวณสลักเกลียว", "เลือกวัสดุ", "คำนวณแบริ่ง"]
keywords_en: ["safety factor", "von Mises stress", "shaft design", "bolted joint", "fatigue Goodman", "bearing life", "material selection"]
related: ["machine-design", "stress-analysis", "tolerance-analysis", "design-for-manufacturing"]
---
# mechanical-design

## When to use
- A shaft, bracket, joint or housing must be sized for given forces, torques or pressures.
- A material or fastener must be selected and justified against yield, fatigue or wear.
- A design must be checked before release, with hand calculations that can be reviewed.

## When NOT to use
- A full finite-element study is required: use `finite-element-analysis`.
- Complete drive-system or machine-level layout: use `machine-design`.

## Procedure
1. Collect the requirements: load cases (static, shock, cyclic), duty life, environment (temperature, corrosion), the applicable code or standard, and units.
2. Draw a free-body diagram for each load case, and find reactions with force and moment balance (sum F = 0, sum M = 0).
3. Select the candidate materials. Take the yield, ultimate and endurance values from a datasheet or standard, and name the source that must be confirmed.
4. Compute stresses at the critical sections: bending sigma = M*c/I, torsion tau = T*r/J, combined with von Mises. Include stress concentration factors.
5. Calculate the safety factor n = allowable strength / stress. For cyclic loads, use a fatigue criterion (for example Goodman) with modifying factors.
6. Check the joints and bearings: bolt preload and joint separation, and bearing life L10 using the catalogue's dynamic load rating.
7. Specify fits and tolerances (ISO 286), surface finish and the coating.
8. Record the assumptions, and the margins to the target factor.

## Output
A calculation sheet (inputs, formulas, results, safety factors), a component specification with material, fits and standard parts, and a list of assumptions needing expert sign-off.

## Verify
- Units are consistent throughout, and results pass an order-of-magnitude check.
- Reactions balance, and the critical section is the one with the highest utilisation.
- The material properties trace to a named source, with the safety factor meeting the stated target.
