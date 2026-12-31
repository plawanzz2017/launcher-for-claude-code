---
name: design-for-manufacturing
group: engineering-cad-simulation
description: "Design-for-manufacturing review of a part against its process (machining, injection molding, sheet metal, casting, AM): features, tolerances, cost drivers. Pick it before releasing a design."
keywords_th: ["ออกแบบเพื่อการผลิต", "DFM", "ตรวจแบบก่อนผลิต", "มุมดราฟต์", "ความหนาผนัง", "ขึ้นรูปพลาสติก", "งานชีทเมทัล", "ลดต้นทุนผลิต"]
keywords_en: ["DFM", "DFMA", "draft angle", "wall thickness", "undercut", "injection molding", "sheet metal bend", "machining cost"]
related: ["tolerance-analysis", "mechanical-design", "machine-design", "lean-manufacturing"]
---
# design-for-manufacturing

## When to use
- A part model is ready and must be checked for the chosen process before quoting or tooling.
- Choosing between processes (CNC, molding, casting, sheet metal, additive) for a given volume.
- A supplier returned DFM comments such as sink marks, warpage, tool access or bend relief issues.

## When NOT to use
- Computing tolerance stack-ups on mating parts: use `tolerance-analysis`.
- Producing the released drawing: use `technical-drawing`.

## Procedure
1. Record process, material and grade, annual volume, finish, and critical-to-function features. Ask for the supplier's design guide and use its limits over general rules.
2. Walk each feature against process rules. Molding: uniform wall, draft on every vertical face, ribs thinner than the wall (commonly about half to 60 percent, confirm per material), radii at corners, undercuts needing slides. Machining: tool access, internal corner radius versus cutter, deep pocket ratio, thin walls. Sheet metal: minimum bend radius by material and thickness, hole-to-bend distance, bend relief. Casting: draft, uniform section, hot spots.
3. Check tolerances against process capability. Flag any tolerance tighter than the process holds typically and any callout that forces extra setups.
4. Reduce part count and fastener variety; check assembly access for tools and orientation (poka-yoke).
5. Identify cost drivers: setups, special tooling, secondary operations, scrap-prone features, material utilization.
6. Rank findings by severity (blocks manufacture, raises cost, cosmetic) and propose a specific change with expected effect.
7. List open questions for the supplier.

## Output
A findings table (feature, rule, issue, severity, proposed change, estimated impact), a process recommendation, and a list of supplier confirmations needed.

## Verify
- Every cited limit comes from the supplier or a named standard, not memory alone.
- Each proposed change keeps fit, function and the stated tolerances intact.
- No feature is left unreviewed from the feature list of the model.
