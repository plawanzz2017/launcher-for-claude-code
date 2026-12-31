---
name: marketing-dashboard
group: sales-marketing-crm
description: "Designs and specifies a marketing performance dashboard: KPI definitions, data joins, reconciliation to platform totals and layout. Pick it for campaign, channel or CRM reporting views."
keywords_th: ["แดชบอร์ดการตลาด", "รายงานแคมเปญ", "ตัวชี้วัดการตลาด", "ROAS", "ต้นทุนต่อลีด", "รายงานผลโฆษณา", "ภาพรวมช่องทาง"]
keywords_en: ["marketing KPI dashboard", "campaign performance report", "CAC ROAS CPL", "channel attribution", "MQL to SQL", "ad spend report", "marketing scorecard", "UTM reporting"]
related: ["dashboard-builder", "data-visualization", "kpi-design", "web-analytics"]
---
# marketing-dashboard

## When to use
- A marketing lead wants one view of spend, leads and revenue across ad platforms and the CRM.
- Existing campaign reports disagree and metric definitions must be fixed.
- A monthly executive marketing review needs a standard KPI pack.

## When NOT to use
- Choosing chart types or visual styling alone belongs to `data-visualization`.
- Generic BI build work unrelated to marketing belongs to `dashboard-builder`.

## Procedure
1. List audience questions and decisions the dashboard supports; drop any metric without a decision.
2. Define each KPI in writing: CTR = clicks / impressions, CPL = spend / leads, CAC = sales and marketing spend / new customers, ROAS = attributed revenue / ad spend, MQL-to-SQL = SQL / MQL. Record the attribution model and window.
3. Map sources (ad platforms, web analytics, CRM) and the join keys, such as UTM parameters and campaign IDs; flag untagged traffic share.
4. Standardize currency, time zone and date grain; handle spend allocated across campaigns.
5. Reconcile totals to each platform export and to finance spend; document the tolerance and gaps.
6. Lay out top KPIs with period-over-period comparison, then channel and campaign drill-downs; keep filters few.
7. Add data freshness stamp, owner and refresh schedule.

## Output
A dashboard specification: KPI dictionary, source and join map, reconciliation table, wireframe or layout, filter list, and refresh and ownership notes.

## Verify
- Dashboard totals match platform and finance exports within the stated tolerance.
- Each KPI formula and denominator in the dictionary matches the calculation actually used.
- Untracked or unattributed traffic is shown, not silently dropped.
