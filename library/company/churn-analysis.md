---
name: churn-analysis
group: sales-marketing-crm
description: "Measure customer churn, find its drivers with survival analysis and a leakage-safe classifier, and produce an at-risk list. Pick it for retention and early-warning work."
keywords_th: ["วิเคราะห์ลูกค้าเลิกใช้", "อัตรา churn", "ลูกค้าที่มีแนวโน้มหายไป", "การรักษาลูกค้า", "สาเหตุที่ลูกค้าออก", "ทำนายลูกค้าเลิก", "อัตราการยกเลิกสมาชิก"]
keywords_en: ["churn rate", "retention analysis", "survival analysis", "at-risk customers", "net revenue retention", "Kaplan-Meier", "churn prediction", "attrition drivers"]
related: ["customer-lifetime-value", "cohort-analysis", "customer-segmentation", "customer-feedback-analysis"]
---
# churn-analysis

## When to use
- Reporting monthly logo and revenue churn and explaining a rise.
- Building an early-warning list of customers likely to leave in the next 30 to 90 days.
- Evaluating whether a retention offer reduced churn versus a control group.

## When NOT to use
- Valuing customers over their lifetime: use `customer-lifetime-value`.
- Plain retention-curve comparison by signup month: use `cohort-analysis`.

## Procedure
1. Define churn explicitly: a cancel date for contractual products, or an inactivity window for non-contractual ones. Derive the window from the inter-purchase-time distribution and confirm it with the user.
2. Fix an observation date and a prediction window. Build features only from data before the observation date to avoid leakage.
3. Compute rates: churn = customers lost in period / customers at period start. Report gross revenue churn and net revenue retention (NRR) separately.
4. Survival view: Kaplan-Meier curves per segment and a Cox model for hazard ratios.
5. Fit a baseline logistic regression, then gradient boosting if it adds value. Split by time, not randomly.
6. Judge with AUC-PR (churn is imbalanced), precision at top decile, lift and calibration, not accuracy.
7. Report drivers as associations, not causes. Test retention offers only with a holdout group.
8. Filter the at-risk list by marketing consent before any outreach.

## Output
A churn report with rates by segment, survival curves, driver ranking, model metrics on the time-split test set and a scored at-risk list with consent flags.

## Verify
- Churned plus retained equals the opening customer count for each period.
- No feature uses information dated after the observation date.
- Test-period lift holds on the later time slice, not only on training data.
