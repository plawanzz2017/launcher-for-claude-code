---
name: power-bi-development
group: business-intelligence-analytics
description: "Build Power BI models and reports: star schema, Power Query M, DAX measures, time intelligence, RLS and refresh. Pick it when the deliverable is a .pbix, semantic model or DAX fix."
keywords_th: ["พัฒนา Power BI", "เขียน DAX", "สร้างรายงาน Power BI", "Power Query", "โมเดลข้อมูล Power BI", "ตั้งค่า RLS", "Power BI ช้า"]
keywords_en: ["DAX measures", "CALCULATE filter context", "star schema", "time intelligence", "row-level security", "incremental refresh", "semantic model", "DAX Studio"]
related: ["dashboard-builder", "power-query-builder", "tableau-development", "data-warehouse"]
---
# power-bi-development

## When to use
- A DAX measure returns wrong totals or blanks and needs debugging of filter context.
- You need a new Power BI semantic model from several source tables with correct relationships.
- A report is slow to open or refresh and must be tuned.

## When NOT to use
- Tool-neutral dashboard planning: use `dashboard-builder`.
- Standalone M query transformations outside a report: use `power-query-builder`.

## Procedure
1. Confirm sources, grain and refresh need (Import, DirectQuery or composite); confirm licensing and gateway constraints with the owner.
2. Shape data in Power Query: remove unused columns, set types, keep query folding intact (check View Native Query).
3. Model as a star schema: facts on the many side, single-direction one-to-many relationships, a marked date table; avoid bidirectional filters unless justified.
4. Write explicit measures, not implicit aggregations. Use DIVIDE for ratios, variables (VAR) for clarity, and CALCULATE with DATEADD or SAMEPERIODLASTYEAR for time intelligence.
5. Add row-level security roles with DAX filters on dimension tables, and test with View as role.
6. Profile performance with Performance Analyzer and DAX Studio; reduce cardinality, avoid heavy iterators over large tables.
7. Configure refresh and, for big facts, incremental refresh with RangeStart and RangeEnd parameters.
8. Document measures and the model in a data dictionary.

## Output
The .pbix or model definition, a measure list with DAX and descriptions, the relationship diagram, RLS roles, and refresh settings with measured load times.

## Verify
- Measure totals match a SQL or Excel recomputation for at least two filter combinations.
- Totals stay correct when slicing by every dimension (no many-to-many surprises).
- RLS tested with at least two roles shows only permitted rows.
