---
name: dashboard-builder
group: business-intelligence-analytics
description: "Plan and build a KPI dashboard: audience, metric hierarchy, layout, filters, data model and refresh. Pick it when you need a working dashboard rather than a single chart or an analysis memo."
keywords_th: ["สร้างแดชบอร์ด", "ออกแบบแดชบอร์ด", "แดชบอร์ดผู้บริหาร", "หน้ารายงาน KPI", "ตัวกรองแดชบอร์ด", "แดชบอร์ดขาย", "รีเฟรชข้อมูลอัตโนมัติ"]
keywords_en: ["executive dashboard", "KPI scorecard layout", "drill-down", "dashboard wireframe", "refresh schedule", "filter design", "self-service BI", "data model"]
related: ["power-bi-development", "tableau-development", "data-visualization", "kpi-design"]
---
# dashboard-builder

## When to use
- Managers want one screen showing sales, margin and targets with filters by region and period.
- An Excel report is being replaced by a refreshable dashboard.
- An existing dashboard is slow or cluttered and needs restructuring around a few questions.

## When NOT to use
- Tool-specific build work in a BI product: use `power-bi-development` or `tableau-development`.
- Choosing the right chart for one dataset: use `data-visualization`.

## Procedure
1. Identify audience and the three to five decisions they make; get KPI definitions from the owner (see `kpi-design`).
2. Sketch a wireframe: headline KPI cards with variance to target and prior period at top, trend in the middle, breakdown and detail below.
3. Design the data model: one fact table at a declared grain, conformed dimensions (date, product, region), and a proper date table.
4. Choose filters and slicers; set defaults (latest complete period) and avoid filters that give blank pages.
5. Specify drill paths (summary to segment to transaction) and tooltips.
6. Define refresh frequency, data latency shown on the page, and row-level access rules if the data is sensitive.
7. Build, then test with real data at full volume; measure load time over several runs.
8. Document metric definitions on a help panel and hand over an owner and change process.

## Output
A wireframe, data-model sketch, metric list with definitions, filter and drill spec, refresh and access plan, and the built dashboard or its build instructions.

## Verify
- Every headline number reconciles to the source report for the same period.
- Each filter combination returns sensible, non-empty results.
- A test user without permission cannot see restricted rows.
