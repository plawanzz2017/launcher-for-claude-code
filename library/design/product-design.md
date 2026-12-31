---
name: product-design
group: engineering-cad-simulation
description: "Turns user needs into a manufacturable product concept with requirements, materials, cost targets and prototype plan. Use when defining or revising a physical product design."
keywords_th: ["ออกแบบผลิตภัณฑ์", "พัฒนาผลิตภัณฑ์ใหม่", "ข้อกำหนดผลิตภัณฑ์", "เลือกวัสดุผลิตภัณฑ์", "ต้นแบบ", "ต้นทุนเป้าหมาย", "ออกแบบเพื่อการผลิต"]
keywords_en: ["product requirements", "concept selection", "DFM DFA", "prototype plan", "target cost", "material selection", "industrial design"]
related: ["design-for-manufacturing", "product-mockup", "mechanical-design", "product-analysis"]
---
# product-design

## When to use
- A new physical product needs requirements, concepts and a first design direction.
- An existing product must be redesigned to cut cost, parts count or assembly time.
- A concept must be prepared for a prototype or pilot build, with risks listed.

## When NOT to use
- Detailed strength sizing of components: use `mechanical-design`.
- Only a visual mock-up or render: use `product-mockup`.

## Procedure
1. Write requirements with measurable limits: function, size, mass, use environment, lifetime, target unit cost at the planned volume. Mark each as must-have or nice-to-have.
2. List the applicable standards and regulations for the product category and market. Name the ones that must be confirmed, rather than assuming.
3. Generate at least three concepts, and score them in a weighted decision matrix (criteria weights sum to 100 percent).
4. Choose a manufacturing process for each part (injection moulding, sheet metal, machining, casting) and the material, with the reason.
5. Apply DFM/DFA rules: minimise the part count, use uniform wall thickness and draft where moulded, and make parts self-locating.
6. Estimate cost per unit (material, process, assembly, tooling amortisation) and compare it with the target.
7. Define the prototype plan: what each prototype tests, the pass criteria, and the test method.
8. Log the open risks and the decisions that need an owner.

## Output
A product brief containing the requirements table, the concept comparison matrix, the chosen architecture with a draft part list, the cost estimate, the prototype test plan, and an open-risk list.

## Verify
- Every requirement has a measurable limit and a verification method.
- Cost rows sum to the total and use stated volumes and assumptions.
- Standards claims are marked as confirmed or to be confirmed, and none is invented.
