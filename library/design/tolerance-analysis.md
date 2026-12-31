---
name: tolerance-analysis
group: engineering-cad-simulation
description: "Tolerance stack-up for assemblies and fits: worst-case, RSS and Monte Carlo, ISO 286 fits, GD&T bonus tolerance. Pick it to check a gap or clearance, or to allocate tolerances."
keywords_th: ["วิเคราะห์ค่าความคลาดเคลื่อน", "tolerance stack", "พิกัดความเผื่อ", "สวมอัด", "งานสวม", "ค่าเผื่อชิ้นส่วน", "GD&T", "ระยะประกอบ"]
keywords_en: ["tolerance stack-up", "worst case", "RSS", "Monte Carlo", "ISO 286 fit", "GD&T", "clearance", "Cpk"]
related: ["technical-drawing", "design-for-manufacturing", "mechanical-design", "parametric-modeling"]
---
# tolerance-analysis

## When to use
- Stacking up a gap or clearance across 4-10 parts to confirm an assembly closes within limits.
- Choosing an ISO 286 hole/shaft fit (for example H7/g6) for a bearing seat, shaft or locating pin.
- Checking whether a GD&T scheme (ASME Y14.5 or ISO 1101) meets a functional requirement, or estimating yield from process Cpk.

## When NOT to use
- Laying out views, dimensions and title blocks: use `technical-drawing`.
- Reviewing features for manufacturability (walls, draft, undercuts): use `design-for-manufacturing`.

## Procedure
1. State the functional requirement as a closed loop: the gap or dimension, its min/max acceptable limits and the unit (mm or inch, never mixed).
2. List every contributor with nominal, tolerance and sign (+/- direction around the loop). Record the drawing revision and datum for each. Mark missing values as items to confirm.
3. Convert unequal tolerances to equal-bilateral form by moving the nominal to the midpoint of the limits.
4. Worst case: T_wc = sum(|t_i|); gap_min = sum(nominal) - T_wc; gap_max = sum(nominal) + T_wc.
5. Statistical: T_rss = sqrt(sum(t_i^2)), valid only for independent, centered, roughly normal contributors. With process data use sigma_i = t_i/(3*Cp). Use Monte Carlo (100k trials or more) for non-normal or angled (nonlinear) loops.
6. Apply geometric rules: bonus tolerance at MMC, floating fastener T = H - F, fixed fastener T = (H - F)/2, where H is hole MMC and F is fastener MMC.
7. Compute margin against the requirement and rank contributors by share t_i^2 / sum(t^2). Propose reallocation on the top two.
8. State what is excluded (thermal growth, deflection, wear, assembly shift).

## Output
A stack table (contributor, nominal, tolerance, sign), worst-case and RSS or Monte Carlo results with margin, a contributor ranking, a proposed tolerance change, and a list of assumptions and values to confirm.

## Verify
- Signed nominals sum to the loop mean, and a closed-loop sketch shows each sign.
- Worst case is at least as wide as RSS, and Monte Carlo mean and sigma match RSS within a few percent for a linear normal loop.
- Units, fit class letters and tolerance grades match the drawing revision cited.
