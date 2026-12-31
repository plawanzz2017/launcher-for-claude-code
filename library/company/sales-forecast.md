---
name: sales-forecast
group: spreadsheet-financial-modeling
description: "Create a sales forecast from history using trend, seasonality or drivers (units x price), with a backtest and error metrics. Use for next-quarter or annual revenue projections."
keywords_th: ["พยากรณ์ยอดขาย", "คาดการณ์รายได้", "แนวโน้มยอดขาย", "ฤดูกาล", "ค่าความคลาดเคลื่อน", "ประมาณการขายรายเดือน"]
keywords_en: ["revenue projection", "seasonality index", "FORECAST.ETS", "MAPE", "backtest", "driver-based forecast"]
related: ["demand-forecasting", "forecasting-model", "trend-analysis", "sales-pipeline"]
---
# sales-forecast

## When to use
- A monthly sales forecast for the next 6 to 12 months is needed from at least two years of history.
- A driver-based plan is needed, for example units by channel times price, to feed a budget.
- Several forecast methods must be compared and the most accurate one chosen.

## When NOT to use
- Forecasting by pipeline stage and win probability: use `sales-pipeline`.
- Forecasting stock demand for replenishment: use `demand-forecasting`.

## Procedure
1. Confirm with the user: product or channel grain, horizon, history length, known one-off events, and whether the forecast is units or value.
2. Clean the history: fill or flag missing periods, remove duplicates, and mark promotions and outages.
3. Build candidate methods: 3-period moving average, linear trend with FORECAST.LINEAR, and FORECAST.ETS with seasonality. Compute seasonality indices as period average divided by overall average.
4. Hold out the last 3 to 6 periods and forecast them. Compute error metrics: MAPE = average of |A - F| / A, WAPE = sum |A - F| / sum A, and bias = sum (F - A) / sum A.
5. Select the method with the lowest holdout error. If no method clearly wins, say so and state the spread.
6. For driver-based forecasts, build units x price per segment with growth assumptions on a separate Assumptions sheet.
7. Add an upper and a lower range from the holdout error and state the stated assumptions.

## Output
A forecast sheet with history, fitted values, forecast, range, a method comparison table with error metrics, and an assumptions list.

## Verify
- Forecast periods follow history without a gap or overlap.
- Holdout errors are computed on data the model did not see.
- The sum of segment forecasts equals the total forecast.
