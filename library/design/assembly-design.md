---
name: assembly-design
group: engineering-cad-simulation
description: "Assembles parts into a constrained, interference-free CAD assembly with a BOM and tolerance stack-up. Use when several components must fit, move and be built together."
keywords_th: ["ประกอบชิ้นส่วน CAD", "แอสเซมบลี", "ตรวจการชนกันของชิ้นส่วน", "คำนวณ tolerance stack", "รายการวัสดุ BOM", "แบบแตกชิ้นส่วน", "เมทชิ้นงาน"]
keywords_en: ["assembly mates", "interference check", "tolerance stack-up", "exploded view", "bill of materials", "degrees of freedom", "fastener selection"]
related: ["bill-of-materials", "bom-validation", "tolerance-analysis", "3d-cad-modeling"]
---
# assembly-design

## When to use
- Several parts must be combined into an assembly with correct mates and motion.
- A gap, clearance or fit between parts depends on a chain of tolerances.
- A BOM and exploded view are needed from the assembly for purchasing and build instructions.

## When NOT to use
- Only creating individual parts: use `3d-cad-modeling`.
- Checking an existing BOM for errors without CAD: use `bom-validation`.

## Procedure
1. Confirm units, the assembly origin, and the part numbering scheme. Identify the fixed (grounded) component.
2. Insert components in build order. Mate with the minimum constraints needed, and check the remaining degrees of freedom match the intended motion (a hinge leaves 1 rotational DOF).
3. Use standard parts for fasteners and bearings, and confirm the designations (thread, length, grade) against the catalogue.
4. Run an interference and clearance check in both static and moving positions, including the fully open and fully closed states.
5. Build tolerance stacks for critical gaps: worst case is the sum of the tolerances, and statistical (RSS) is the square root of the sum of the squares. Compare the result with the required minimum and maximum gap.
6. Check access for tools and hands during assembly, and the order of installation.
7. Generate the BOM (item, part number, description, quantity, material) and the exploded view. Verify the quantities against the model.
8. Record the unresolved fit issues and the proposed changes.

## Output
The assembly file, an interference report, tolerance stack calculations with pass/fail, a BOM, an exploded view, and the issue list.

## Verify
- Interference check shows no unintended collisions in any motion position.
- BOM quantities equal the counts in the model, and no part is missing a number.
- Each critical stack meets the required gap under worst case, or the risk is stated under RSS.
