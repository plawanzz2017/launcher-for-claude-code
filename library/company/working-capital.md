---
name: working-capital
group: finance-accounting-audit
description: "Analyze and improve working capital: DSO, DIO, DPO, cash conversion cycle, and cash released by changing terms. Pick it when cash is tied up in receivables, stock or payables."
keywords_th: ["เงินทุนหมุนเวียน", "วงจรเงินสด", "วันเก็บหนี้", "วันขายสินค้า", "วันจ่ายหนี้", "ลูกหนี้ค้างนาน", "สต็อกจมเงิน"]
keywords_en: ["cash conversion cycle", "DSO DIO DPO", "net working capital", "receivables days", "cash release", "payment terms", "current ratio"]
related: ["cashflow-management", "accounts-receivable", "accounts-payable", "inventory-optimization"]
---
# working-capital

## When to use
- Cash is short although profit is positive, and management wants to know where cash is tied up.
- A customer or supplier terms change must be valued in cash terms.
- Benchmarking the cash conversion cycle by period, entity or business line.

## When NOT to use
- Weekly cash planning and funding gaps: use `cashflow-management`.
- Chasing individual overdue invoices: use `accounts-receivable`.

## Procedure
1. Fix the period and basis (average or closing balances, 365 or 360 days) and apply it consistently across all periods.
2. Pull receivables, inventory and payables from the balance sheet, and tie each to its sub-ledger total.
3. Compute DSO = receivables ÷ credit sales × days; DIO = inventory ÷ COGS × days; DPO = payables ÷ COGS (or purchases) × days. Cash conversion cycle = DIO + DSO − DPO.
4. Net working capital = operating current assets − operating current liabilities. Exclude cash and debt, and state the exclusions.
5. Decompose changes between periods: volume or seasonality versus change in days. Use the ageing and slow-moving stock reports to isolate the drivers.
6. Value a lever: cash released = change in days × daily sales (or COGS). Weigh the cost of early-payment discounts against the financing cost.
7. Check for window dressing around period-end, such as delayed payments and early shipments.
8. Rank initiatives by cash impact, effort and risk to the customer or supplier relationship.

## Output
A metrics table by period (DSO, DIO, DPO, CCC, NWC), a driver bridge, a lever-by-lever cash release estimate, and a prioritized action list.

## Verify
- Balances used match the trial balance and sub-ledgers.
- The same day-count and averaging basis is used in every period compared.
- Cash released plus remaining balance equals the original balance.

## Limits
This is not financial advice. Changing supplier terms, credit policy or factoring arrangements affects contracts and relationships, and needs review by the finance lead and, where relevant, legal counsel.
