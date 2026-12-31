---
name: defect-analysis
group: quality-assurance-testing
description: "Analyze defect data to find where bugs are injected and escape: Pareto by component, defect density, DRE, aging. Use after a test cycle or release to decide where to improve."
keywords_th: ["วิเคราะห์ข้อบกพร่อง", "ความหนาแน่นข้อบกพร่อง", "พาเรโต", "สาเหตุข้อบกพร่อง", "อัตราบั๊กหลุดรอด", "สรุปบั๊กรายโมดูล"]
keywords_en: ["defect density", "defect removal efficiency", "pareto chart defects", "defect escape rate", "orthogonal defect classification", "defect aging"]
related: ["bug-triage", "root-cause-analysis", "test-reporting", "technical-debt-analysis"]
defers_to: ["diagnose"]
---
# defect-analysis

## When to use
- Post-release, production bugs exceeded expectations and the team wants to know which phase missed them.
- One module seems to generate most bugs and you need numbers to prove it.
- A retrospective needs evidence about injection phase vs detection phase.

## When NOT to use
- Ordering today's incoming reports: use `bug-triage`.
- Debugging one failing behavior: use `root-cause-analysis`.

## Procedure
1. Export defects from the tracker with: component, severity, phase injected, phase detected, found-by (test, review, customer), status, opened/closed dates. Fix missing or inconsistent categories first.
2. Exclude duplicates, rejected, and "cannot reproduce" items; state the exclusion rule.
3. Compute defect density = defects / size (KLOC or function points, whichever the project uses). Confirm the size source and that it is the same release scope.
4. Compute DRE = defects found before release / (found before + found after release). Report the observation window for post-release.
5. Build a Pareto by component and by cause category (requirements, design, coding, data, environment); mark the ~80% cutoff.
6. Compute aging (open days) and mean time to fix per severity; flag outliers.
7. Check for reopen rate, since high values suggest weak fixes or weak verification.
8. Propose 2-3 actions tied to the top categories, each with an owner and a metric.

## Output
A short analysis report with the metric table, Pareto chart data, injection-vs-detection matrix, and prioritized recommendations.

## Verify
- Category counts sum to the total after exclusions.
- DRE and density denominators match the same release and time window.
- Each recommendation maps to a specific top category in the data.
