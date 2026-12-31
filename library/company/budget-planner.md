---
name: budget-planner
group: spreadsheet-financial-modeling
description: "Creates a periodised budget by category and cost center, with phasing and budget-vs-actual variance. Use for annual budgets, departmental plans, or budget tracking sheets."
keywords_th: ["วางแผนงบประมาณ", "จัดทำงบประมาณประจำปี", "งบประมาณรายเดือน", "เปรียบเทียบงบกับจริง", "งบแผนก", "ตั้งงบ"]
keywords_en: ["annual budget", "budget vs actual", "cost center budget", "monthly phasing", "contingency", "headcount budget", "variance"]
related: ["budget-control", "variance-analysis", "project-budgeting", "cashflow-forecast"]
---
# budget-planner

## When to use
- A department head needs a 12-month budget split by expense category and month.
- Finance wants a budget-vs-actual tracker that flags overspending by cost center.
- A budget must be revised after a headcount or price assumption changed.

## When NOT to use
- Investigating why actuals deviated from plan in depth: use `variance-analysis`.
- Controlling spend and approvals during the year: use `budget-control`.

## Procedure
1. Confirm fiscal year start, currency, cost center and account structure, and prior-year actuals as the baseline source.
2. Define the category list once and map each line to its cost center and account code.
3. Build drivers: headcount x salary x on-cost, volume x unit cost, contract schedules; avoid typing monthly totals directly.
4. Phase annual amounts across months using explicit weights that sum to 100% per line, or by known timing such as payment dates.
5. Add a contingency line as a stated percentage of the relevant base, not a plug.
6. Add an actuals import area and compute variance = actual - budget and variance % = variance / budget with a guard against zero budget; state the sign convention (favourable vs adverse) for revenue and cost lines.
7. Cross-foot: sum of months = annual total, sum of cost centers = company total.
8. Document assumptions and any unconfirmed figures.

## Output
A budget workbook with assumptions, monthly budget by line, summary by cost center and category, budget-vs-actual variance view, and a short note of key assumptions and open items.

## Verify
- Phasing weights sum to exactly 100% for every line.
- Company total equals the sum of cost centers and the sum of categories.
- A deliberate test actual above budget shows the variance with the intended sign.
