---
name: spc-analysis
group: manufacturing-supply-chain
description: "Build and interpret control charts and capability (Cp, Cpk) from process measurements. Use when judging stability, limits or capability of a characteristic."
keywords_th: ["ควบคุมกระบวนการเชิงสถิติ", "แผนภูมิควบคุม", "ค่า Cpk", "ขีดจำกัดควบคุม", "กระบวนการไม่เสถียร", "ความสามารถของกระบวนการ"]
keywords_en: ["control chart", "Xbar-R chart", "Cpk capability", "Western Electric rules", "I-MR chart", "subgroup sampling"]
related: ["quality-control", "statistical-analysis", "tolerance-analysis", "anomaly-detection"]
---
# spc-analysis

## When to use
- A critical dimension drifts and you need to know if the process is in statistical control.
- A customer requests Cp/Cpk evidence for a characteristic.
- Control limits on an existing chart look wrong after a process change.

## When NOT to use
- Designing inspection plans and handling NCRs: use `quality-control`.
- General hypothesis tests or regression on non-process data: use `statistical-analysis`.

## Procedure
1. Confirm characteristic, spec limits (USL, LSL), measurement system and rational subgroup design.
2. Pick chart type: Xbar-R or Xbar-S for subgroups, I-MR for single readings, p/np/c/u for attribute data.
3. Gather at least 20-25 subgroups; check data for normality and autocorrelation before relying on limits.
4. Compute limits: Xbar chart = grand mean +/- A2 x Rbar; R chart UCL = D4 x Rbar, LCL = D3 x Rbar (take constants from a standard table for the subgroup size).
5. Judge stability with the R/S chart first, then the mean chart; apply Western Electric or Nelson rules and note which are used.
6. Remove points only for documented assignable causes and recompute.
7. Only when stable, compute sigma-within = Rbar / d2, Cp = (USL - LSL) / 6 sigma, Cpk = min((USL - mean), (mean - LSL)) / 3 sigma.
8. Recommend actions and a re-check interval.

## Output
Chart set with limits, rule violations table, capability summary (n, mean, sigma, Cp, Cpk) and recommendations.

## Verify
- Cpk is never reported for an unstable process without that warning.
- Control limits are computed from data, never from spec limits.
- Subgroup constants match the actual subgroup size.
