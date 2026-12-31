---
name: pcb-design
group: engineering-cad-simulation
description: "Guides PCB design from netlist to fabrication outputs: stackup, footprints, trace width, clearance, impedance and DFM checks. Use for board layout and review."
keywords_th: ["ออกแบบ PCB", "แผงวงจรพิมพ์", "เลย์เอาต์บอร์ด", "ขนาดเส้นทองแดง", "stackup", "ไฟล์ Gerber", "ตรวจ DRC", "footprint"]
keywords_en: ["PCB layout", "stackup", "trace width", "impedance control", "DRC", "Gerber", "footprint library", "IPC-2221"]
related: ["electrical-schematic", "thermal-simulation", "bom-validation", "design-for-manufacturing"]
---
# pcb-design

## When to use
- Laying out a new board from an approved schematic and netlist.
- Choosing stackup, trace widths and clearances for current, voltage and impedance targets.
- Reviewing a board before releasing Gerber/drill files to a fabricator.

## When NOT to use
- Drawing the circuit itself and cable sizing: use `electrical-schematic`.
- Heat flow analysis of the assembly: use `thermal-simulation`.

## Procedure
1. Collect the requirements: board size, layer count, current per net, voltage, signal speeds, environment, and the fabricator's capability sheet (min trace/space, drill, tolerances), which must be confirmed with the vendor.
2. Verify every footprint against the datasheet land pattern (IPC-7351 conventions), checking pin 1, pad size and courtyard.
3. Define the stackup and net classes; derive trace width for current from IPC-2221 / IPC-2152 curves for the allowed temperature rise, and check creepage/clearance for the working voltage.
4. Place components by function; put decoupling capacitors close to the supply pins; keep connectors on board edges.
5. Route critical nets first. Control impedance with a field solver or the fab's calculator, keeping return paths continuous over an unbroken reference plane.
6. Run DRC and ERC, then compare the netlist against the schematic.
7. Add fiducials, silkscreen, and thermal relief; check solder mask and paste.
8. Generate Gerber, drill, pick-and-place and the BOM; review the files in a separate viewer.

## Output
PCB project files, fabrication package (Gerber, drill, stackup drawing, assembly drawing), BOM with footprints, and a design-rule and assumptions note.

## Verify
- DRC reports zero errors, and the layout netlist matches the schematic netlist.
- Gerber files load in an independent viewer with correct layer order, outline and drill alignment.
- Trace widths and impedance values are recomputed for the highest-current and controlled nets.
