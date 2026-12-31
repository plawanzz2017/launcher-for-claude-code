---
name: financial-dashboard
group: spreadsheet-financial-modeling
description: "Build a spreadsheet dashboard of finance KPIs (revenue, margin, EBITDA, cash, DSO) driven by a period selector and tied to source data. Use for monthly executive finance views."
keywords_th: ["แดชบอร์ดการเงิน", "ตัวชี้วัดการเงิน", "สรุปผู้บริหาร", "กำไรขั้นต้น", "กระแสเงินสด", "รายงานภาพรวมรายเดือน"]
keywords_en: ["finance KPI", "executive dashboard", "EBITDA margin", "DSO", "period selector", "KPI tiles"]
related: ["dashboard-builder", "kpi-design", "financial-reporting", "data-visualization"]
---
# financial-dashboard

## When to use
- A CFO or owner wants one page showing revenue, gross margin, EBITDA, cash and working capital for a chosen month.
- A manual monthly pack should become a refreshable dashboard linked to a data sheet.
- KPI tiles need targets and trend against last month and last year.

## When NOT to use
- Choosing chart types for non-finance data: use `data-visualization`.
- Building the full financial statements from the ledger: use `three-statement-model`.

## Procedure
1. Confirm with the user: audience, KPI list and exact definitions, targets, currency, fiscal calendar and refresh frequency.
2. Load source data into one flat Excel Table with columns for period, account, entity and amount. Do not type numbers into the dashboard sheet.
3. Compute KPIs with SUMIFS keyed on a period selector cell. Examples: gross margin percent = (revenue minus COGS) / revenue; DSO = receivables / revenue times days in period; EBITDA margin = EBITDA / revenue.
4. Add comparison columns: prior month, prior year, budget and percent change. Handle a zero denominator with IFERROR.
5. Add 4 to 6 charts: trend lines for revenue and margin, a bridge for EBITDA and a bar chart by segment. Use consistent colors and axes that start at zero for bars.
6. Add a Tie-out block that compares each tile with the source total or with the reported financial statements.
7. Lock formula cells, protect the sheet except the selector, and document each KPI definition in a Notes sheet.

## Output
A workbook with a Data sheet, a Calc sheet, a one-page Dashboard, a Tie-out block and a KPI definitions sheet.

## Verify
- Every tile equals the source total for the same period, with difference 0.
- Changing the selector to a period with no data shows blanks or n/a, not errors.
- A KPI recomputed by hand for one period matches the tile.
