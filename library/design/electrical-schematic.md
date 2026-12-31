---
name: electrical-schematic
group: engineering-cad-simulation
description: "Creates and checks electrical schematics: symbols, wire numbering, protection, cable sizing and voltage drop. Use for control panels, power distribution and wiring diagrams."
keywords_th: ["แบบวงจรไฟฟ้า", "ไดอะแกรมไฟฟ้า", "ตู้ควบคุม", "เลือกขนาดสายไฟ", "แรงดันตก", "เบรกเกอร์", "สัญลักษณ์ไฟฟ้า", "single line diagram"]
keywords_en: ["single line diagram", "control panel wiring", "cable sizing", "voltage drop", "circuit protection", "IEC 60617", "wire numbering", "short circuit"]
related: ["pcb-design", "technical-drawing", "2d-cad-drafting", "motor-control"]
---
# electrical-schematic

## When to use
- Drawing a control panel or power distribution schematic from a load list.
- Sizing cables and breakers and checking voltage drop for a feeder.
- Reviewing an existing schematic for missing protection, cross-references or numbering errors.

## When NOT to use
- Board-level layout and routing of copper: use `pcb-design`.
- Drive tuning and motor control algorithms: use `motor-control`.

## Procedure
1. Confirm the supply system (voltage, phases, frequency, earthing), the governing wiring standard and edition (e.g. IEC 60364 or the local installation code), and the symbol standard (e.g. IEC 60617).
2. Build the load list: tag, kW or A, voltage, duty, starting method.
3. Compute the design current, e.g. three-phase I = P / (√3 · V · cos φ · η), with the diversity or demand factors the code allows.
4. Select the protective device and cable: apply derating for temperature and grouping from the code tables, then check the breaker against the cable ampacity and the available fault level.
5. Check voltage drop, e.g. ΔV = √3 · I · (R cos φ + X sin φ) · L for three-phase, against the allowed percentage (confirm the limit).
6. Draw the schematic with consistent tags, sheet and column cross-references, and unique wire numbers.
7. Add terminal and cable schedules, earthing and emergency-stop circuits.
8. List assumptions and items for a qualified electrical engineer to approve.

## Output
Schematic sheets, a load list, cable and breaker schedule with calculations, a terminal schedule and an assumptions and open-items list.

## Verify
- Every device tag appears once in the BOM and each coil or contact has a matching cross-reference.
- Cable ampacity after derating is not less than the breaker rating or design current.
- Voltage drop is recalculated by hand for the longest run and passes the confirmed limit.
