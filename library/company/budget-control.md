---
name: budget-control
group: finance-accounting-audit
description: "Monitor spending against approved budgets: commitments, actual vs budget variance, overspend alerts and virement/approval checks. Pick it for in-year budget discipline."
keywords_th: ["ควบคุมงบประมาณ", "งบประมาณเทียบกับจริง", "เกินงบ", "ภาระผูกพัน PO", "โอนงบประมาณ", "อนุมัติงบเพิ่ม", "ติดตามงบรายเดือน"]
keywords_en: ["budget vs actual", "overspend", "commitment tracking", "virement", "budget availability check", "forecast to year end", "cost center budget"]
related: ["budget-planner", "variance-analysis", "project-budgeting", "management-accounting"]
---
# budget-control

## When to use
- A cost centre or project needs a monthly actual-versus-budget review with year-end outlook.
- A purchase request must be checked against available budget including open commitments.
- A budget transfer or increase request needs to be assessed against the approval rules.

## When NOT to use
- Creating next year's budget from scratch: use `budget-planner`.
- Root-cause analysis of price, volume and mix variances: use `variance-analysis`.

## Procedure
1. Confirm the budget version (original, revised, approved transfers), period, and the cost-centre or project hierarchy.
2. Extract actuals from the GL and open purchase orders or requisitions as commitments, tying actuals to the trial balance.
3. Compute available budget = approved budget − actuals − commitments. Compute the variance = actual − budget, with sign convention stated, and variance % = variance ÷ budget.
4. Apply thresholds from the control policy (confirm the percentage and amount limits) and flag breaches by owner.
5. Prepare a year-end forecast: actual to date + commitments + remaining run-rate, and separate one-offs from recurring spend.
6. Check each transfer or increase has an authorized approver under the approval matrix, and that the total of transfers nets to zero within the same budget envelope.
7. Detect timing issues: accruals missing, invoices posted to the wrong cost centre, and unbudgeted capital items expensed.
8. List the exceptions with the proposed action and the decision owner.

## Output
A budget-control report with a budget/actual/commitment/available table per cost centre, a flagged-exceptions list, a year-end forecast, and a log of requested transfers and their approval status.

## Verify
- Actuals by cost centre sum to the GL expense total for the period.
- Budget version totals match the approved budget document, and transfers net to zero.
- Each flagged breach is above the policy threshold, and none is missed on a re-sort by variance %.

## Limits
This is not financial or audit advice. Budget approvals and policy exceptions remain with authorized management. Public-sector or grant budgets may carry legal rules that need confirmation.
