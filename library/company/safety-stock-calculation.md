---
name: safety-stock-calculation
group: manufacturing-supply-chain
description: "Calculate safety stock from demand and lead-time variability for a target service level, using z-score formulas. Pick it to size the buffer for specific items."
keywords_th: ["คำนวณสต็อกสำรอง", "safety stock", "ระดับการให้บริการ", "ความผันผวนของดีมานด์", "lead time ไม่แน่นอน", "กันชนสินค้า"]
keywords_en: ["service level z-score", "fill rate", "demand variability", "lead time variability", "buffer stock", "forecast error sigma"]
related: ["inventory-optimization", "inventory-model", "demand-forecasting", "material-requirements-planning"]
---
# safety-stock-calculation

## When to use
- You need the buffer quantity for an item given a target cycle service level such as 95%.
- Supplier lead times vary and the current safety stock was set by rule of thumb.
- Planners must justify safety stock values entered in MRP master data.

## When NOT to use
- Whole-portfolio policy with ABC classes and EOQ: use `inventory-optimization`.
- Building the demand forecast itself: use `demand-forecasting`.

## Procedure
1. Choose the service metric: cycle service level (probability of no stockout per cycle) or fill rate. They need different formulas; confirm which the business means.
2. Get demand history and lead-time history in the same time unit (days or weeks). Remove one-off spikes only with a documented reason.
3. Use the standard deviation of forecast error, not raw demand, when a forecast drives replenishment.
4. Combined formula: SS = z * sqrt(L * sigma_d^2 + d^2 * sigma_L^2), with z = NORM.S.INV(service level). Example check: z is about 1.645 at 95%.
5. If only demand varies, SS = z * sigma_d * sqrt(L). If only lead time varies, SS = z * d * sigma_L.
6. For intermittent or lumpy demand, the normal assumption fails; test with a histogram and consider bootstrapping or a Poisson-based method.
7. Round to pack size and compare against current SS and storage limits; compute the cost change = delta SS x unit cost x holding rate.
8. Document the review period and add it to L if using periodic review.

## Output
A table per item: mean demand, sigma, mean lead time, sigma_L, service target, z, SS, ROP, and cost impact, plus stated assumptions.

## Verify
- Units of d, sigma_d, L and sigma_L are consistent.
- Raising the service level raises SS monotonically for every item.
- A backtest on history shows the achieved service level near the target.
