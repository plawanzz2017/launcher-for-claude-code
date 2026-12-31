---
name: demand-forecasting
group: manufacturing-supply-chain
description: "Forecast product demand from sales history using baseline and statistical models with accuracy metrics and bias checks. Pick it to produce forecasts feeding supply plans."
keywords_th: ["พยากรณ์ความต้องการสินค้า", "พยากรณ์ยอดขาย", "คาดการณ์อุปสงค์", "ค่าความคลาดเคลื่อน MAPE", "ฤดูกาลสินค้า", "แบบจำลองพยากรณ์", "ข้อมูลยอดขายย้อนหลัง"]
keywords_en: ["time series forecast", "MAPE WAPE", "exponential smoothing", "seasonality", "forecast bias", "Croston intermittent", "holdout backtest"]
related: ["sales-forecast", "forecasting-model", "production-planning", "safety-stock-calculation"]
---
# demand-forecasting

## When to use
- Planners need a 3-12 month SKU-level forecast to drive production and purchasing.
- Forecast accuracy is poor and you must find whether the cause is bias, seasonality or noisy data.
- Items are slow-moving with many zero-demand periods and need a suitable method.

## When NOT to use
- Revenue targets by sales team and pipeline: use `sales-forecast`.
- Converting the forecast into schedules or orders: use `production-planning` or `material-requirements-planning`.

## Procedure
1. Define level (SKU, family, location), bucket (week/month) and horizon; confirm whether history is shipments or true demand, and flag stock-outs that censored sales.
2. Clean history: fix duplicates and returns, mark promotions and one-off events, and adjust outliers with a documented rule rather than silent deletion.
3. Profile each series: length, trend, seasonality (ACF or seasonal strength), and intermittency using ADI and CV-squared to classify smooth, erratic, intermittent or lumpy.
4. Fit candidate models: naive and seasonal naive as baselines, moving average, Holt-Winters/ETS, ARIMA; use Croston or SBA for intermittent items.
5. Backtest with rolling-origin holdout, never random splits; compute WAPE = sum|A-F| / sum A, MAPE for non-zero series only, and bias = sum(F-A) / sum A.
6. Select the model per series that beats seasonal naive on holdout; otherwise keep the baseline. Add prediction intervals.
7. Apply documented overrides for known events, tagged as judgmental, and measure their value added later.
8. Hand the forecast with error and bias to planners for safety stock sizing.

## Output
A forecast table per SKU and period (point, lower/upper bound, model used), an accuracy table versus baseline and a notes list of assumptions and overrides.

## Verify
- Accuracy was measured on out-of-sample periods only, and beats the seasonal naive baseline.
- Aggregated SKU forecasts reconcile with the family-level forecast within stated tolerance.
- Stock-out periods and promotions were handled, not read as real low demand.
