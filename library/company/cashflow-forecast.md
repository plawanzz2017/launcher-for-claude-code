---
name: cashflow-forecast
group: spreadsheet-financial-modeling
description: "Builds a periodic cash receipts and payments forecast with opening/closing balances and shortfall alerts. Use for weekly or monthly liquidity planning and what-if scenarios."
keywords_th: ["ประมาณการกระแสเงินสด", "พยากรณ์เงินสด", "สภาพคล่อง", "เงินสดรับจ่าย", "เงินสดขาดมือ", "แผนเงินสด 13 สัปดาห์"]
keywords_en: ["cash flow forecast", "13-week cash flow", "liquidity forecast", "direct method", "cash shortfall", "receipts and disbursements", "DSO DPO"]
related: ["cashflow-management", "working-capital", "scenario-modeling", "budget-planner"]
---
# cashflow-forecast

## When to use
- A business needs a rolling 13-week cash forecast to see whether it can cover payroll and suppliers.
- A lender or owner asks for monthly cash projections for the next 12 months.
- Management wants to test how a 30-day customer payment delay affects the cash balance.

## When NOT to use
- Day-to-day cash handling and treasury policy: use `cashflow-management`.
- Projecting full financial statements: use `three-statement-model`.

## Procedure
1. Confirm opening cash (tie to the bank statement), period length, currency, and minimum cash buffer.
2. Classify flows: receipts (customer collections, other income, financing), payments (suppliers, payroll, rent, tax, capex, debt service).
3. Convert sales and purchases to cash timing using collection and payment lags (DSO and DPO assumptions by customer or supplier group), not accrual dates.
4. Set dates for tax and statutory payments from the client's tax calendar; mark any date not confirmed.
5. Compute closing = opening + total receipts - total payments, and make each period's opening equal the previous closing.
6. Add scenarios (base, delayed collections, cost increase) via a selector, and compute headroom = closing - minimum buffer.
7. Flag every period where headroom is negative and quantify the gap.
8. Summarise the lowest cash point, its date, and the funding need.

## Output
A forecast table by period with receipts, payments, net flow, opening, closing, and headroom, a scenario comparison, and a short summary of shortfall periods and amounts.

## Verify
- First opening balance equals the bank balance; each opening equals the prior closing.
- Sum of net flows across periods equals closing minus first opening.
- Switching scenario to delayed collections lowers cash and never raises it.
