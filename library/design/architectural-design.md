---
name: architectural-design
group: engineering-cad-simulation
description: "Develops building layouts from an area program: zoning, circulation, egress and code checks, producing plans and a design brief. Use for concept and schematic design of buildings."
keywords_th: ["ออกแบบสถาปัตยกรรม", "แปลนอาคาร", "ผังพื้น", "ทางหนีไฟ", "พื้นที่ใช้สอย", "กฎหมายควบคุมอาคาร", "ระยะร่น", "แบบร่างอาคาร"]
keywords_en: ["floor plan", "space programming", "egress path", "building code check", "massing study", "setback", "circulation", "schematic design"]
related: ["bim-modeling", "2d-cad-drafting", "structural-design", "technical-drawing"]
---
# architectural-design

## When to use
- Turning a client area schedule into a zoned floor plan and massing.
- Checking a layout for egress distances, stair widths, accessibility and setbacks.
- Preparing a schematic design package before structural and MEP coordination.

## When NOT to use
- Member sizing and load calculations: use `structural-design`.
- Producing a coordinated parametric model with element data: use `bim-modeling`.

## Procedure
1. Collect the site data (boundary, orientation, FAR/coverage, setbacks) and the brief; confirm the applicable building regulations and edition (e.g. Thai building control act and ministerial regulations) with the user.
2. Build the area program table: room, count, net area (m²), adjacency, and target gross-to-net efficiency.
3. Draw adjacency and bubble diagrams, then zone by function, privacy and services.
4. Lay out the grid and circulation; check corridor widths, stair count and travel distance to exits against the confirmed code.
5. Check daylight, ventilation and openings area ratios, and accessibility clearances (e.g. turning space, ramp slope).
6. Reconcile the grid with structural spans and shaft locations; flag clashes.
7. Tabulate compliance: each regulation, required value, provided value, pass/fail.
8. State assumptions, unresolved items and options considered.

## Output
A design brief with the area schedule, plan and section sketches or drawing files, a code-compliance table, and an assumptions and open-issues list.

## Verify
- Sum of room areas plus circulation equals the gross floor area and stays within the permitted FAR.
- Every egress path is measured on the plan and passes the confirmed limit.
- Drawing dimensions and units match the program and the site boundary.
