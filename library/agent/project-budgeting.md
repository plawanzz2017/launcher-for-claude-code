---
name: project-budgeting
group: project-workflow-automation
description: "Build a project budget from WBS-level estimates with contingency, approval thresholds, cost baseline and EVM tracking. Use when sizing or controlling project cost."
keywords_th: ["งบประมาณโครงการ", "ประมาณการต้นทุน", "สำรองฉุกเฉิน", "ฐานต้นทุน", "ติดตามค่าใช้จ่าย", "ขออนุมัติงบ", "ใช้งบเกิน"]
keywords_en: ["bottom-up estimate", "cost baseline", "contingency reserve", "S-curve", "CPI EAC", "BAC", "cost control"]
related: ["budget-planner", "budget-control", "variance-analysis", "work-breakdown-structure"]
---
# project-budgeting

## When to use
- A project needs a first budget to submit for approval.
- Actual spend is drifting from plan and the forecast at completion must be recalculated.
- A scope change needs a cost impact figure and an approval route.

## When NOT to use
- Company-wide annual budgeting: use `budget-planner`.
- Analyzing why actuals differ for a finished period: use `variance-analysis`.

## Procedure
1. Take the approved WBS and estimate each work package bottom-up: labor (hours x rate), purchases, licenses, travel, and external services. Confirm rates and the currency with finance.
2. State the estimating method and accuracy range for each package (analogous, parametric, three-point (O + 4M + P) / 6).
3. Add contingency for identified risks (linked to the risk register) and keep management reserve separate; the cost baseline includes contingency but not management reserve.
4. Mark capital vs operating items and tax treatment such as VAT; confirm the rules with finance rather than assuming them.
5. Phase the budget by month to produce the planned-value S-curve.
6. Define approval thresholds and who signs each spend level, and a change control rule for baseline changes.
7. Track with EVM: CPI = EV / AC, CV = EV - AC, EAC = BAC / CPI (when the variance is expected to persist), ETC = EAC - AC, TCPI = (BAC - EV) / (BAC - AC).
8. Report forecast and variance each period with causes and corrective actions.

## Output
A budget workbook (WBS code, estimate basis, amount, contingency, monthly phasing, approver), the cost baseline S-curve data, and a tracking sheet with CPI, EAC and variance explanations.

## Verify
- Package totals reconcile to the budget total and to the WBS with no uncosted package.
- Contingency is traceable to specific risks, and reserves are not double counted.
- EVM figures recompute from raw EV, AC and PV inputs.
