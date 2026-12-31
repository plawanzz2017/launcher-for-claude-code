---
name: what-if-analysis
group: business-intelligence-analytics
description: "Flex key assumptions in a KPI or financial model to measure impact on outcomes, using scenario tables, data tables or goal seek. Pick it to answer 'what happens if' questions."
keywords_th: ["วิเคราะห์สถานการณ์สมมติ", "ถ้าเปลี่ยนราคาจะเป็นอย่างไร", "จำลองสถานการณ์", "ปรับสมมติฐาน", "goal seek", "ตารางสถานการณ์"]
keywords_en: ["scenario table", "data table", "goal seek", "assumption flexing", "best base worst case", "break-even shift"]
related: ["scenario-modeling", "sensitivity-analysis", "financial-model-builder", "forecasting-model"]
---
# what-if-analysis

## When to use
- Leadership asks what profit or volume results if price, cost, or demand changes by a given percent.
- You must find the input value needed to hit a target (for example the volume for a margin goal).
- A plan needs best, base and worst cases side by side.

## When NOT to use
- Ranking which input matters most across a full range: use `sensitivity-analysis`.
- Building a long-range multi-driver plan: use `scenario-modeling`.

## Procedure
1. Define the output KPI and its formula; identify the driver inputs and mark each as controllable or external.
2. Reproduce the current baseline from actuals; the model must match reported results before any change.
3. Isolate assumptions in one input block with units and source; no hard-coded numbers inside formulas.
4. Define scenarios (base, upside, downside) with ranges justified by history, such as observed min and max over comparable periods.
5. Run changes one at a time first, then combined; for solving a target use goal seek or solve algebraically, for example required volume = (fixed cost + target profit) / unit contribution.
6. Check interactions and constraints: capacity limits, price elasticity, minimum order, cannibalization.
7. Present delta versus baseline in absolute and percent terms, with a tornado or scenario chart.

## Output
An assumptions table, scenario result table (KPI, delta vs base, delta %), chart, and a note on which assumptions are least certain.

## Verify
- The base scenario equals the actual reported figure.
- Reverting every input to baseline returns the original output exactly.
- Results stay plausible at extremes (no negative volumes, no costs unrelated to volume moving with it).
