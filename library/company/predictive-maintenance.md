---
name: predictive-maintenance
group: manufacturing-supply-chain
description: "Design condition-based failure prediction from vibration, temperature, oil or process signals. Use when moving from calendar PM to monitored thresholds or models."
keywords_th: ["บำรุงรักษาเชิงคาดการณ์", "วิเคราะห์การสั่นสะเทือน", "ทำนายเครื่องจักรเสีย", "ตรวจสภาพเครื่อง", "เซนเซอร์ติดตามเครื่อง", "อายุคงเหลือเครื่องจักร"]
keywords_en: ["condition monitoring", "vibration analysis", "remaining useful life", "P-F interval", "failure prediction", "alert threshold"]
related: ["maintenance-planning", "anomaly-detection", "downtime-analysis", "sensor-integration"]
---
# predictive-maintenance

## When to use
- A critical rotating asset fails unexpectedly and sensor data may give early warning.
- Deciding which assets justify condition monitoring versus fixed-interval PM.
- Tuning alert thresholds that produce too many false alarms.

## When NOT to use
- Scheduling calendar PM and crew hours: use `maintenance-planning`.
- Generic outlier detection unrelated to equipment failures: use `anomaly-detection`.

## Procedure
1. Select assets by failure cost and detectable failure modes (FMEA); confirm available signals and sampling rates.
2. Set the technique per failure mode: vibration, thermography, oil analysis, current signature; confirm applicable severity standards (e.g. ISO 20816 for machine vibration) before using limits.
3. Estimate the P-F interval and set the inspection interval to no more than half of it.
4. Establish baselines per asset in healthy operating states; separate load and speed regimes.
5. Label history with confirmed failure dates from work orders; split train/test by time, never randomly.
6. Build thresholds or a model (trend, Weibull for remaining life, or classifier); measure recall, precision and lead time before failure.
7. Define alert response: who, within what time, which work order, and safe-stop criteria.
8. Compare cost: monitoring cost vs avoided downtime and repair.

## Output
An asset-by-signal monitoring plan, threshold or model spec with evaluation metrics, and an alert-response procedure.

## Verify
- Test data comes strictly after training data in time.
- Lead time between alert and failure exceeds the time needed to plan and execute repair.
- False-alarm rate is stated and acceptable to maintenance staff.
