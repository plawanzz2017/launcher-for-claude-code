---
name: structural-design
group: engineering-cad-simulation
description: "Sizes and checks structural members and frames against load combinations and a named code, with traceable assumptions. Use for beams, columns, slabs, connections, foundations."
keywords_th: ["ออกแบบโครงสร้าง", "คำนวณคาน", "คำนวณเสา", "น้ำหนักบรรทุก", "ตรวจสอบกำลังรับน้ำหนัก", "โครงสร้างเหล็ก", "โครงสร้างคอนกรีต", "แรงลม"]
keywords_en: ["load combination", "beam sizing", "utilization ratio", "deflection check", "member capacity", "foundation design", "steel connection", "RC slab"]
related: ["stress-analysis", "finite-element-analysis", "bim-modeling", "architectural-design"]
---
# structural-design

## When to use
- Sizing a steel or RC beam, column or slab for given spans, loads and material grades.
- Checking an existing member or connection for a new equipment load or change of use.
- Producing a calculation package with load takedown to footings.

## When NOT to use
- Detailed stress or buckling studies with meshed models: use `finite-element-analysis` or `stress-analysis`.
- Space planning, egress or facade layout: use `architectural-design`.

## Procedure
1. Confirm the governing code and edition (e.g. ACI 318, AISC 360, Eurocode, or the Thai ministerial regulations and wind/seismic standards that apply) and the material grades; do not assume them.
2. Fix units (kN, m, MPa) and the structural system, spans, supports and load paths.
3. Build the load cases: dead, superimposed dead, live, wind, seismic. Derive tributary widths (w = q × tributary width).
4. Form code load combinations (LRFD or ASD as the code requires) and find the governing case.
5. Compute demands (e.g. simply supported: M = wL²/8, V = wL/2) or take them from a frame analysis.
6. Check capacity: flexure, shear, axial and buckling, connections, bearing. Report the utilization ratio = demand/capacity for each.
7. Check serviceability: deflection 5wL⁴/(384EI) against the code limit (confirm L/ratio), vibration, crack control.
8. Record all assumptions and open items for the responsible engineer's review.

## Output
A calculation report: inputs and code basis, load table, combinations, member-by-member demand/capacity table with utilization ratios, assumptions, limitations and a list of items needing licensed-engineer sign-off.

## Verify
- Hand-check the governing member with an independent simple formula, within a few percent.
- Total vertical reactions equal the sum of applied loads, and units are consistent throughout.
- Every utilization ratio traces to a named code clause and a stated load combination.
