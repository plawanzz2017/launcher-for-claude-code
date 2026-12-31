---
name: three-statement-model
group: spreadsheet-financial-modeling
description: "Builds integrated income statement, balance sheet, and cash flow statement that balance and roll forward. Use for full corporate forecasts, lending cases, or valuation inputs."
keywords_th: ["งบการเงินสามงบ", "งบกำไรขาดทุน งบดุล งบกระแสเงินสด", "โมเดลงบการเงิน", "งบดุลไม่สมดุล", "ประมาณการงบการเงิน", "เชื่อมโยงงบ"]
keywords_en: ["3-statement model", "integrated financial statements", "balance sheet balances", "indirect cash flow", "debt schedule", "retained earnings roll-forward", "PP&E schedule"]
related: ["financial-model-builder", "financial-statement-analysis", "working-capital", "scenario-modeling"]
---
# three-statement-model

## When to use
- A company needs a 3-5 year forecast where profit, assets, debt, and cash move together.
- A lender asks for projected covenant ratios derived from forecast statements.
- A DCF needs free cash flow derived from a consistent set of projected statements.

## When NOT to use
- A simple revenue and cost forecast with no balance sheet: use `financial-model-builder`.
- Analysing historical statements only: use `financial-statement-analysis`.

## Procedure
1. Load historical statements, confirm the accounting framework (for example TFRS or IFRS; confirm which applies), and check that the opening balance sheet balances.
2. Forecast the income statement from drivers: revenue growth or volume x price, margins, opex ratios, tax rate.
3. Build supporting schedules: working capital (receivable days, inventory days, payable days), PP&E (opening + capex - depreciation = closing), debt (opening + draws - repayments = closing; interest on opening or average balance), equity roll-forward.
4. Compute retained earnings = prior + net income - dividends.
5. Build the cash flow statement by the indirect method from net income, non-cash items, working capital changes, capex, and financing flows.
6. Link closing cash from the cash flow statement into the balance sheet; do not plug it.
7. If interest uses average balances, add an iteration or circularity switch and document it.
8. Add checks: assets - (liabilities + equity) = 0 each period; cash flow net change = change in balance sheet cash.

## Output
A workbook with assumptions, schedules, three linked statements, a checks sheet, and a short summary of key ratios and assumptions.

## Verify
- Balance check is zero in every forecast period, including after changing a scenario input.
- Cash flow net change reconciles to balance sheet cash movement.
- Each schedule's closing balance equals the corresponding balance sheet line.
