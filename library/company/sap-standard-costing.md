---
name: sap-standard-costing
group: erp-sap-enterprise-systems
description: "Analyze SAP standard costing: standard price (S) maintenance, marking and release, price differences and production-order variance categories. Use for standard cost integrity and variance explanation."
keywords_th: ["ต้นทุนมาตรฐาน SAP", "ราคามาตรฐาน", "ส่วนต่างราคา", "variance การผลิต", "CK24", "ปล่อยราคามาตรฐาน", "ปิด order"]
keywords_en: ["standard cost", "STPRS", "CK24 price release", "production variance", "KKS1 variance calculation", "price difference PRD", "CO88 settlement"]
related: ["sap-product-costing", "sap-actual-costing", "variance-analysis", "purchase-price-variance"]
---
# sap-standard-costing

## When to use
- Validate that standard prices were marked and released correctly at year start or mid-year.
- Break down production-order variance into price, quantity, lot-size and other categories.
- Investigate price differences on goods receipts for S-controlled materials.

## When NOT to use
- Building the cost estimate itself: use `sap-product-costing`.
- Purchase price variance against vendor invoices only: use `purchase-price-variance`.

## Procedure
1. Confirm release, company code, plant, period and the materials in scope; verify price control = S in MBEW (VPRSV).
2. Read current standard price STPRS with price unit PEINH and future/marked price ZKPRS and date ZKDAT from MBEW.
3. Confirm the cost estimate behind the price: status, costing date and release (compare KEKO to MBEW); a released price with no matching estimate needs an explanation.
4. Recalculate revaluation at release: (new price - old price) / PEINH x stock quantity; compare to the posting.
5. For orders, read variances by category from the order variance results after calculation (KKS1/KKS2) and confirm the category names in the system.
6. Check that target cost = target quantity x standard price, and actual cost = debits from goods issues and activities.
7. Confirm settlement (CO88 or the single-order variant) reached the correct receiver accounts, with no unsettled variance.
8. Summarize by plant, product and period; mark records excluded.

## Output
A variance table per order (target, actual, price, quantity, lot size, remaining), a price-release reconciliation, and an exceptions list.

## Verify
- Target minus actual equals the sum of the variance categories.
- Revaluation posting equals the recomputed difference.
- Settled amounts equal calculated variances with no open balance.
