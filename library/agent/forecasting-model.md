---
name: forecasting-model
group: ai-ml-agent-engineering
description: "Build and evaluate time-series forecasting models with baselines, rolling-origin validation, MASE/WAPE metrics and prediction intervals. Use for predicting a numeric series over a horizon."
keywords_th: ["พยากรณ์ล่วงหน้า", "โมเดลอนุกรมเวลา", "ทำนายยอดขาย", "พยากรณ์ความต้องการ", "ฤดูกาล", "ช่วงความเชื่อมั่น"]
keywords_en: ["time series", "forecast horizon", "seasonal naive", "rolling origin", "ARIMA", "prediction interval", "backtest"]
related: ["demand-forecasting", "sales-forecast", "trend-analysis", "model-evaluation"]
---
# forecasting-model

## When to use
- Forecasting weekly SKU demand or daily load for the next 4-12 periods with a trained model.
- Comparing ETS, ARIMA, or gradient boosting with lag features against a naive baseline.
- Adding calibrated prediction intervals to an existing point forecast.

## When NOT to use
- Business-level demand planning without model building: use `demand-forecasting`.
- Checking a finished model with generic metrics only: use `model-evaluation`.

## Procedure
1. Fix the target, frequency, horizon and decision the forecast feeds; list which covariates are known at forecast time (calendar, price plan) versus unknown.
2. Profile the series: gaps, duplicate timestamps, outliers, structural breaks, intermittency (share of zeros), seasonal periods.
3. Build baselines first: naive, seasonal naive, moving average. Any model must beat them.
4. Split by time only, never shuffle. Use rolling-origin cross-validation with an expanding or sliding window and a gap equal to the real data latency.
5. Fit candidates (ETS/ARIMA, boosted trees on lag and rolling features, or others the data justifies). Compute lags and rolling stats strictly from past values to avoid leakage.
6. Score per horizon step with MAE, RMSE, sMAPE, WAPE and MASE (MAE divided by in-sample naive MAE). Use pinball loss and empirical interval coverage for quantiles; use MASE or WAPE for intermittent series since MAPE breaks at zeros.
7. Inspect residuals for autocorrelation and bias by segment, season and holiday.
8. Define monitoring: rolling error versus baseline, drift alarm, retrain cadence, fallback to baseline.

## Output
A forecasting report plus reproducible code: data spec, baseline and model scores per fold and horizon, interval coverage, leakage notes, serialized model with seed and library versions, and a monitoring plan.

## Verify
- Re-run one fold with features recomputed from truncated history; scores must match, otherwise there is leakage.
- The chosen model beats seasonal naive on MASE in most folds, not just the average.
- Nominal 80% intervals cover roughly 80% of held-out points.
