---
name: pivot-table-builder
group: spreadsheet-financial-modeling
description: "Design PivotTables from a clean source table: row/column/value fields, grouping, calculated fields and slicers, with grand totals reconciled to source. Use for summarizing data by category or period."
keywords_th: ["สร้าง Pivot Table", "พิวอทเทเบิล", "สรุปข้อมูลตามหมวด", "สรุปยอดขายรายเดือน", "ทำรายงานสรุป Pivot", "จัดกลุ่มวันที่", "สร้าง Slicer"]
keywords_en: ["pivot table", "summarize by category", "group by month", "calculated field", "slicer", "data model measure", "cross-tab report"]
related: ["dashboard-builder", "spreadsheet-reporting", "power-query-builder", "chart-generator"]
---
# pivot-table-builder

## When to use
- Sales, cost or headcount rows must be summarized by region, product and month.
- A manager wants an interactive summary with slicers and drill-down.
- A report needs year-over-year or percent-of-total comparisons from transaction data.

## When NOT to use
- The goal is a polished dashboard with charts as the main product: use `dashboard-builder`.
- The source needs merging or unpivoting first: use `power-query-builder`.

## Procedure
1. Inspect the source: one header row, no blank headers, no merged cells, no subtotal rows, one data type per column.
2. Convert the range to an Excel Table (or load to the Data Model) so the pivot grows with new rows.
3. Fix type problems first: text-numbers (they make value fields default to Count instead of Sum), dates as text, and trailing spaces that split categories.
4. Define the question: rows, columns, values (Sum, Count, Average, Distinct Count via Data Model), filters.
5. Group dates into months, quarters and years; for Thai fiscal years add a helper column rather than relying on calendar grouping.
6. Add calculations deliberately: Show Values As (% of column total, difference from), calculated fields for simple ratios, DAX measures for ratios of sums so ratios are not summed.
7. Set options: refresh on open, preserve formatting, disable autofit jitter, add slicers and timelines.
8. Reconcile: the pivot grand total must equal a direct SUM of the source column for the same filters.

## Output
A workbook with the source Table and one or more PivotTables on a report sheet, a note listing field definitions and filters, and the reconciliation figure.

## Verify
- Grand total equals SUM over the source with the same filters, and row counts match.
- After adding a test row to the Table and refreshing, the pivot includes it.
- No "(blank)" categories or split duplicate names remain unexplained.
