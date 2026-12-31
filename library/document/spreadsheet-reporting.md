---
name: spreadsheet-reporting
group: spreadsheet-financial-modeling
description: "Build period reports in a spreadsheet from raw data using lookups, SUMIFS and control totals. Use for monthly or quarterly report packs that must tie to source."
keywords_th: ["ทำรายงานใน excel", "รายงานประจำเดือน", "สรุปยอดด้วย sumifs", "รายงานเปรียบเทียบงวด", "ตรวจยอดรวมรายงาน", "สร้างรายงานสรุป excel"]
keywords_en: ["monthly report pack", "SUMIFS summary", "XLOOKUP report", "period comparison", "control totals", "report template workbook"]
related: ["pivot-table-builder", "financial-reporting", "executive-reporting", "dashboard-builder"]
---
# spreadsheet-reporting

## When to use
- A recurring monthly or quarterly report must be rebuilt from a raw data tab with consistent formulas.
- Actuals, budget and prior period need side-by-side columns with variance and variance %.
- A report must tie to a ledger or system total before circulation.

## When NOT to use
- The goal is an interactive dashboard or BI model: use `dashboard-builder`.
- The task is only an ad hoc pivot: use `pivot-table-builder`.

## Procedure
1. Fix the report grain and period: rows (entity, account, product), columns (month, YTD, prior year), and the period-end date in one input cell.
2. Keep a Data tab (raw, untouched), an Assumptions tab (period, rates, mappings) and a Report tab; no hardcoded numbers in report formulas.
3. Pull values with SUMIFS or XLOOKUP/INDEX-MATCH keyed on the period cell and mapping table; use exact-match lookups and wrap with IFERROR only where a blank is intended.
4. Compute variance as Actual minus Budget, and variance % as variance divided by ABS(Budget), guarding zero denominators.
5. Add a checks block: report total minus source total must be 0, cross-footing of rows equals column totals, unmapped-key count equals 0.
6. Format for reading: number formats, units in headers, frozen panes, print area, consistent sign convention.
7. Document sources, as-of date and known exclusions on a Notes tab.

## Output
A workbook with Data, Assumptions, Report and Checks tabs, plus a short summary of key movements and any open reconciling items.

## Verify
- Every check cell shows 0 and no cell contains #REF!, #N/A or #DIV/0!.
- Changing the period cell updates all figures; no value is typed over a formula.
- Grand total ties to the source system total for the same period.
