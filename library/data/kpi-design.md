---
name: kpi-design
group: business-intelligence-analytics
description: "Define KPIs with exact formulas, grain, owners, targets and data sources, and check they are measurable and hard to game. Pick it when metrics are missing, disputed or inconsistent."
keywords_th: ["ออกแบบ KPI", "กำหนดตัวชี้วัด", "นิยาม KPI", "ตั้งเป้าหมาย KPI", "ตัวชี้วัดผลงาน", "OKR กับ KPI", "สูตรคำนวณ KPI"]
keywords_en: ["metric definition", "leading vs lagging indicators", "North Star metric", "OKR", "metric dictionary", "SMART targets", "Goodhart's law", "KPI tree"]
related: ["business-analysis", "performance-scorecard", "dashboard-builder", "data-validation"]
---
# kpi-design

## When to use
- Two departments report different numbers under the same KPI name and you need one agreed definition.
- A new product or process needs a small KPI set tied to a business goal.
- Targets exist but nobody can say how each is computed, who owns it, or where the data comes from.

## When NOT to use
- Analyzing why an existing KPI moved: use `business-analysis`.
- Laying out the metrics on a screen: use `dashboard-builder`.

## Procedure
1. Start from the business goal and decision each KPI informs; drop metrics that drive no decision.
2. Build a KPI tree (goal, drivers, sub-drivers) and mark each as leading or lagging.
3. Write each definition: formula, numerator and denominator, grain, filters, time zone, handling of nulls, refunds and late data. Example: conversion rate = orders / sessions, same-day cohort.
4. Name the source system and table or field for every input; flag inputs that do not yet exist.
5. Set targets with baseline, direction, thresholds (red/amber/green) and review cadence; base them on at least several periods of history.
6. Pair each KPI with a counter-metric to resist gaming (e.g. speed with defect rate).
7. Assign an owner, an update frequency and a data-quality check.
8. Register everything in a metric dictionary and mark the version and effective date.

## Output
A metric dictionary table (name, goal link, formula, grain, source, owner, target, thresholds, counter-metric, cadence) plus the KPI tree.

## Verify
- Two analysts compute the KPI independently from the dictionary and get the same number.
- Every input maps to a real, accessible source field.
- Each KPI has a counter-metric and a named owner.
