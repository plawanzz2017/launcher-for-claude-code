---
name: profit-center-analysis
group: finance-accounting-audit
description: "Analyze profit center results: reconcile PC ledger to GL, compute segment margin and ROI, flag unassigned and transfer-price items. Use for PC P&L reviews or month-end PC checks."
keywords_th: ["วิเคราะห์ศูนย์กำไร", "profit center", "กำไรตามส่วนงาน", "กระทบยอดศูนย์กำไร", "margin ต่อ profit center", "รายงานผลการดำเนินงานส่วนงาน"]
keywords_en: ["profit center accounting", "PCA reconciliation", "segment margin", "contribution margin", "transfer pricing", "dummy profit center", "segment P&L"]
related: ["profitability-analysis", "margin-analysis", "sap-co-analysis", "variance-analysis"]
---
# profit-center-analysis

## When to use
- Month-end review of revenue, cost and margin by profit center against budget or prior period.
- Reconciling profit center totals to the general ledger and explaining the difference.
- Checking that intercompany or inter-center transfers are priced and eliminated consistently.

## When NOT to use
- Cost center spend analysis only: use `sap-cost-center`.
- Product or customer profitability rather than organizational units: use `profitability-analysis`.

## Procedure
1. Confirm the period, currency, chart of accounts, and profit center hierarchy/standard hierarchy version with the user.
2. Identify the source: classic EC-PCA (GLPCA/GLPCT) or New G/L profit center fields (FAGLFLEXA/FAGLFLEXT). Confirm which the system uses before querying.
3. Reconcile: sum of all profit centers per account must equal the GL account balance. List differences by account.
4. Isolate balances on the dummy/unassigned profit center and trace each posting to its document.
5. Compute contribution margin = revenue - variable costs; segment margin = contribution margin - directly attributable fixed costs; ROI = segment profit / capital employed (confirm the capital definition).
6. Separate internal transfers and check that sender and receiver sides net to zero at the agreed transfer price.
7. Compare actual vs budget/prior year and rank variances by absolute amount, with a stated materiality threshold.

## Output
A workbook with a reconciliation sheet (PC vs GL by account), a margin table per profit center, an exceptions list with document references, and a short findings summary.

## Verify
- Total across profit centers equals GL total per account and for the whole statement.
- Intercompany/transfer lines net to zero after elimination.
- Every exception row cites a source document or table key.

## Limits
Output is analytical support, not accounting, audit or tax advice. Transfer-pricing policy, allocation methods and sign-off need a qualified accountant or controller.
