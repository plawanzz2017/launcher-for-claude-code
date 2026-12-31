---
name: tableau-development
group: business-intelligence-analytics
description: "Build Tableau workbooks and data sources: relationships, calculated fields, LOD expressions, extracts, parameters and dashboard actions. Pick it when the deliverable is a Tableau workbook or calc fix."
keywords_th: ["พัฒนา Tableau", "สร้างแดชบอร์ด Tableau", "LOD expression", "calculated field", "Tableau extract", "Tableau ช้า", "พารามิเตอร์ Tableau"]
keywords_en: ["Tableau LOD FIXED", "table calculations", "order of operations", "Hyper extract", "data source filter", "dashboard actions", "Tableau parameters", "Performance Recording"]
related: ["dashboard-builder", "power-bi-development", "data-visualization", "chart-generator"]
---
# tableau-development

## When to use
- A Tableau view shows wrong numbers because of join fan-out or a misplaced filter.
- You need FIXED, INCLUDE or EXCLUDE level-of-detail calculations, for example customer-level first-order date.
- A workbook is slow and you must decide between live and extract and trim the dashboard.

## When NOT to use
- Tool-neutral layout and KPI planning: use `dashboard-builder`.
- Picking chart types only: use `data-visualization`.

## Procedure
1. Confirm sources, grain, refresh need and deployment target (Desktop, Server, Cloud); confirm limits with the owner.
2. Model the data source: prefer relationships over joins for differing grains; check row counts per table before and after combining.
3. Choose live versus extract; for extracts, filter at the data source and hide unused fields, and schedule refresh.
4. Write calculations in the right layer: row-level, aggregate, LOD or table calculation. Remember order of operations: extract filters, data source filters, context, FIXED LOD, dimension filters, measure filters, table calcs.
5. Use context filters or FIXED LODs when a Top N must apply after another filter.
6. Add parameters, sets and actions for interactivity; keep the number of sheets per dashboard small.
7. Run Performance Recording, fix the slowest queries, and repeat the measurement several times.
8. Document calculated fields with plain-language descriptions.

## Output
The workbook (.twb/.twbx) or build notes, a calculated-field catalogue with formulas, data source description, and performance findings.

## Verify
- A pivot of the underlying data in SQL or Excel matches the view totals.
- Totals do not change when an unrelated dimension is added (no fan-out).
- Top N and LOD results stay correct under each dashboard filter.
