---
name: cashflow-management
group: finance-accounting-audit
description: "Manage operating cash: build a rolling 13-week cash view, monitor liquidity and covenant headroom, and plan funding gaps. Pick it for treasury-style cash control."
keywords_th: ["บริหารกระแสเงินสด", "ประมาณการเงินสด 13 สัปดาห์", "สภาพคล่อง", "เงินสดขาดมือ", "วงเงินกู้สำรอง", "งบกระแสเงินสด", "ติดตามเงินสดรับจ่าย"]
keywords_en: ["13-week cash flow", "liquidity management", "cash runway", "funding gap", "covenant headroom", "direct method cash forecast", "cash burn"]
related: ["cashflow-forecast", "working-capital", "budget-planner", "financial-model-builder"]
---
# cashflow-management

## When to use
- The business needs a rolling short-term cash view with weekly receipts and payments.
- Management asks how long cash lasts, or whether a loan covenant or facility limit will be breached.
- Payment timing across suppliers, payroll and tax needs to be prioritized when cash is tight.

## When NOT to use
- A long-horizon projection driven by assumptions and scenarios: use `cashflow-forecast`.
- Optimizing receivable, payable and inventory days: use `working-capital`.

## Procedure
1. Fix the start date, currency, and the opening cash from the reconciled bank balances, not ledger estimates.
2. Build receipts by week from the receivables ageing, applying collection patterns from history. Flag disputed or overdue items separately.
3. Build payments by week from payables due dates, payroll, loan instalments, lease and tax calendars (confirm the filing and payment deadlines with the company's tax adviser).
4. Add one-off items: capex, dividends, grants, intercompany.
5. Compute: closing cash = opening + receipts − payments. Headroom = closing cash + undrawn committed facility − minimum cash buffer.
6. Run downside cases such as a 10-20% collections slip or delayed major customer, and show the week of first shortfall.
7. Compare forecast with actual each week, record the variance by line, and update the collection assumptions.
8. List actions with owners: defer, accelerate, draw, or negotiate terms.

## Output
A weekly cash schedule (direct method) with opening, receipts, payments, closing and headroom; a downside table; a forecast-vs-actual variance table; and an action list.

## Verify
- Opening cash agrees to reconciled bank balances, and each week's closing becomes the next opening.
- Receipts total reconciles to the receivables ageing, and payments to the payables due list.
- Covenant and facility terms are quoted from the agreement, not from memory.

## Limits
This is not financial advice. Funding, covenant and tax-timing decisions require the CFO and, where relevant, the lender or a qualified adviser. Forecasts depend on uncertain assumptions.
