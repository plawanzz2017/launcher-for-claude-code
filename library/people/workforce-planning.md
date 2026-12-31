---
name: workforce-planning
group: hr-legal-administration
description: "Forecasts headcount demand vs supply, attrition and hiring gaps with scenarios and labour cost. Pick it for annual headcount budgets or restructuring analysis."
keywords_th: ["วางแผนอัตรากำลัง", "พยากรณ์จำนวนพนักงาน", "อัตราการลาออก", "งบกำลังคน", "ช่องว่างอัตรากำลัง", "แผนสรรหา", "headcount plan"]
keywords_en: ["headcount forecast", "attrition rate", "supply demand gap", "FTE planning", "hiring plan", "succession planning", "labour cost model"]
related: ["capacity-planning", "organization-design", "org-chart-builder", "resource-allocation"]
---
# workforce-planning

## When to use
- Building next year's headcount plan and hiring budget by department.
- Estimating the impact of attrition or a new project on staffing gaps.
- Comparing scenarios (growth, freeze, restructure) with their labour cost.

## When NOT to use
- Designing reporting lines or structure: use `organization-design`.
- Short-term task or machine capacity: use `capacity-planning`.

## Procedure
1. Confirm planning horizon, headcount definitions (FTE vs heads, contractors) and the data source; note authorization to use personnel data.
2. Compute opening headcount by unit and role from the HR master list; reconcile to payroll count.
3. Compute attrition rate = leavers in period ÷ average headcount; split voluntary and involuntary, and trend by tenure.
4. Estimate demand from workload drivers (volume ÷ productivity per FTE) or approved business plans.
5. Project supply = opening − expected attrition + internal moves + confirmed hires; gap = demand − supply.
6. Cost each scenario: base pay × (1 + on-costs). Confirm current statutory contributions and benefit rates with payroll rather than assuming them.
7. Run sensitivity on attrition and demand (±10%) and list assumptions.
8. Check hiring lead times against the gap timeline.

## Output
A workbook-style table of demand, supply, gap and cost per scenario, an assumptions list, and a short summary for management approval.

## Verify
- Opening headcount ties to the payroll register.
- Gap equals demand minus supply in every row.
- Attrition uses average, not closing, headcount.

## Limits
This is not professional advice. Redundancy, restructuring and contract changes need review by HR and an employment lawyer under local labour law; headcount data about individuals is confidential.
