---
name: purchase-price-variance
group: manufacturing-supply-chain
description: "Calculate and explain purchase price variance (actual vs standard price) by material, vendor and period, separating price from quantity effects. Pick it for PPV reviews."
keywords_th: ["ผลต่างราคาซื้อ", "PPV", "ราคามาตรฐานกับราคาจริง", "วิเคราะห์ผลต่างราคา", "ต้นทุนวัตถุดิบเปลี่ยน", "ปรับราคามาตรฐาน"]
keywords_en: ["PPV", "standard vs actual price", "price variance report", "invoice price variance", "standard cost revision", "material price variance"]
related: ["procurement-analysis", "variance-analysis", "sap-standard-costing", "production-cost-analysis"]
---
# purchase-price-variance

## When to use
- Month-end review needs to explain why material cost deviates from standard.
- Buyers need a per-vendor or per-material PPV ranking to target negotiations.
- Deciding whether standard prices need revision after a run of persistent variances.

## When NOT to use
- Broader variance across usage, labor and volume: use `variance-analysis`.
- Spend patterns and sourcing strategy without a standard-price comparison: use `procurement-analysis`.

## Procedure
1. Confirm the PPV recognition point: at goods receipt or at invoice receipt. The two give different timing and amounts.
2. Extract receipts or invoices with material, vendor, quantity, price unit, currency, standard price and posting date. In SAP, the PO history table (for example EKBE) and material valuation data are likely sources; confirm table names on the system.
3. Normalize price units (per 1, per 100, per 1000) and unit of measure before comparing.
4. PPV = (actual price - standard price) x actual quantity. Positive means unfavorable for a cost view; state your sign convention.
5. Convert foreign currency at the rate used by the ledger, and separate the exchange-rate effect from the pure price effect.
6. Decompose: contract price change, spot or off-contract buying, freight and surcharges, and mix between vendors.
7. Roll up by material, vendor, buyer and period; rank by absolute PPV value.
8. Recommend standard revisions only where variance is persistent over several periods.

## Output
A PPV table by material and vendor with quantity, prices, variance value, driver tags, plus a summary of top contributors and actions.

## Verify
- Total PPV reconciles to the ledger variance account for the same period.
- Sign convention is stated and consistent across all tables.
- A sample of five lines recomputed from raw price, quantity and currency matches.
