---
name: plant-layout
group: engineering-cad-simulation
description: "Plans factory or process plant layout using flow analysis, adjacency scoring, clearances and material handling cost. Use when placing equipment, lines, storage and aisles."
keywords_th: ["ผังโรงงาน", "วางผังเครื่องจักร", "การไหลของวัสดุ", "ทางเดินรถ", "พื้นที่จัดเก็บ", "ปรับปรุงผังไลน์ผลิต", "ระยะห่างเครื่องจักร", "ลดระยะขนย้าย"]
keywords_en: ["facility layout", "systematic layout planning", "from-to chart", "relationship chart", "material handling distance", "equipment spacing", "aisle width", "line balancing"]
related: ["piping-design", "lean-manufacturing", "2d-cad-drafting", "warehouse-optimization"]
---
# plant-layout

## When to use
- Laying out a new production line or relocating machines in an existing building.
- Reducing travel distance between workstations, stores and docks.
- Preparing an equipment arrangement with maintenance and safety clearances.

## When NOT to use
- Pipe routing and line sizing: use `piping-design`.
- Rack and pick-path optimization inside a warehouse: use `warehouse-optimization`.

## Procedure
1. Gather the product-quantity data (P-Q analysis), routings, equipment footprints (L×W×H, in metres), utilities and the building constraints (columns, doors, floor loads).
2. Build the from-to chart of flows (units or loads per period) and the activity relationship (REL) chart, per Muther's Systematic Layout Planning.
3. Draw the relationship diagram, then add space requirements to form the space relationship diagram.
4. Generate 2–3 candidate layouts; score each by total weighted distance, sum(flow × distance × cost per unit-distance).
5. Add clearances for operator access, maintenance, forklift turning radius and aisle widths; confirm the required values with the site safety and fire rules rather than assuming them.
6. Check egress routes, hazard separation and utility reach (power, air, drainage).
7. Compare candidates on handling cost, area use and expandability, then recommend one.
8. Record assumptions and the data to be validated on site.

## Output
A scaled layout drawing per candidate, the from-to and REL tables, a scoring comparison, a clearance checklist and a recommendation memo.

## Verify
- The total of equipment and aisle areas fits the building footprint and column grid.
- Recomputed flow × distance totals match the table for the recommended layout.
- Every flow in the from-to chart appears on the drawn path with no unplanned crossing.
