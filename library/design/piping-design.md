---
name: piping-design
group: engineering-cad-simulation
description: "Sizes and routes process piping: line sizing, pressure drop, wall thickness, material class and support spacing. Use for P&ID-to-line-list work and pipe routing checks."
keywords_th: ["ออกแบบท่อ", "คำนวณขนาดท่อ", "ความดันตก", "ความหนาท่อ", "ซัพพอร์ตท่อ", "line list", "เส้นทางท่อ", "ท่อโรงงาน"]
keywords_en: ["line sizing", "pressure drop", "pipe wall thickness", "Darcy-Weisbach", "pipe class", "isometric", "pipe support spacing", "ASME B31.3"]
related: ["plant-layout", "stress-analysis", "cfd-simulation", "technical-drawing"]
---
# piping-design

## When to use
- Sizing lines from flow rates and allowable velocity or pressure drop.
- Selecting wall thickness and pipe class for a given design pressure and temperature.
- Routing and checking a pipe run, supports and isometric before issue.

## When NOT to use
- Full flexibility and nozzle load analysis with a stress tool: use `stress-analysis`.
- Detailed 3D flow field studies: use `cfd-simulation`.

## Procedure
1. Confirm the governing code (e.g. ASME B31.3 for process piping), fluid properties, design and operating pressure and temperature, and the corrosion allowance.
2. Build the line list from the P&ID: line number, service, from/to, flow, material class.
3. Size each line: compute velocity v = Q/A and check against the project limits; calculate pressure drop with Darcy-Weisbach, ΔP = f (L/D) (ρv²/2), plus fittings via K-values or equivalent length.
4. Compute minimum wall thickness, e.g. t = PD / (2(SEW + PY)) plus allowances and mill tolerance; take S, E, W, Y from the code tables, confirming values rather than recalling them.
5. Select the schedule, flange rating and gasket from the project pipe class.
6. Route the line with slopes, vent/drain points, valve access and clearances; set support spacing from span tables or a deflection check.
7. Flag lines needing formal flexibility analysis (hot, large, or attached to sensitive nozzles).
8. Document assumptions and open data.

## Output
A line list with sizing results, a wall thickness calculation sheet, routing sketch or isometrics, and an assumptions and flagged-lines list.

## Verify
- Velocity and ΔP are recalculated by hand for the worst line and agree.
- Selected schedule thickness exceeds the required thickness plus allowances.
- Line numbers, pipe classes and units match the P&ID and line list with no orphan lines.
