---
name: promotion-analysis
group: sales-marketing-crm
description: "Measure the incremental lift, cannibalization, pull-forward and ROI of a discount or coupon promotion against a baseline or control group. Pick it for post-campaign evaluation."
keywords_th: ["วิเคราะห์โปรโมชั่น", "ผลตอบแทนโปรโมชั่น", "ยอดขายเพิ่มจากส่วนลด", "คูปองส่วนลด", "ยอดขายตกหลังโปร", "แย่งยอดขายสินค้าตัวอื่น", "ประเมินแคมเปญลดราคา"]
keywords_en: ["promo lift", "incremental sales", "promotion ROI", "cannibalization", "pull-forward", "difference in differences", "coupon redemption", "baseline forecast"]
related: ["pricing-strategy", "campaign-planning", "margin-analysis", "conversion-analysis"]
---
# promotion-analysis

## When to use
- A discount campaign ended and finance asks whether it made money.
- Comparing several coupon or bundle offers by incremental profit, not gross sales.
- Checking whether a promotion only pulled demand forward from later weeks.

## When NOT to use
- Setting the regular list price: use `pricing-strategy`.
- Planning a new campaign calendar: use `campaign-planning`.

## Procedure
1. Confirm promo window, SKUs, channels, eligible customers, mechanic (percent off, coupon, bundle) and the data source for sales and redemptions.
2. Build the baseline: a matched control group of stores or customers with difference-in-differences, or a forecast from the pre-period with same-weekday seasonality. State which one was used.
3. Incremental units = actual units - baseline units. Lift % = incremental / baseline.
4. Measure the post-promo dip over the following weeks to quantify pull-forward, and net it against the lift.
5. Check sibling SKUs for cannibalization and complementary products for halo effect.
6. Incremental profit = incremental units x promo unit margin - baseline units x discount per unit (given to buyers who would have bought anyway) - fixed promo cost.
7. ROI = incremental profit / total promo cost.
8. Put a bootstrap confidence interval on lift and ROI, and say when the interval includes zero.

## Output
A promotion scorecard per offer: baseline method, lift, pull-forward, cannibalization, incremental profit, ROI with interval, and a keep, change or stop recommendation.

## Verify
- Baseline plus incremental units reconciles to actual promo-period units.
- The control group had no other promotion or stock-out during the window.
- Discount cost uses units sold at discount, matching redemption records.
