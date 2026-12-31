---
name: sap-pp-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP PP production orders: status, confirmations, component consumption, yield and goods-movement reconciliation. Use for order-level shop-floor data questions."
keywords_th: ["วิเคราะห์ใบสั่งผลิต SAP", "คำสั่งผลิต", "production order", "ยอดผลิตจริง", "ตรวจสอบ confirmation", "การเบิกวัตถุดิบ", "SAP PP"]
keywords_en: ["production order analysis", "AFKO AFPO", "order confirmation AFRU", "COOIS", "yield variance", "TECO orders", "RESB reservations"]
related: ["sap-bom-analysis", "sap-routing-analysis", "production-planning", "material-requirements-planning"]
---
# sap-pp-analysis

## When to use
- Reconcile planned vs delivered quantity for production orders in one plant and period.
- Find orders with confirmations but no goods receipt, or released orders aging without activity.
- Compare component requirement vs actual issue to explain material usage variance.

## When NOT to use
- Cost or variance valuation of orders: use `sap-standard-costing` or `sap-actual-costing`.
- Master data quality of BOM or routing itself: use `sap-bom-analysis` or `sap-routing-analysis`.

## Procedure
1. Confirm release (ECC or S/4HANA), plant (WERKS), order types (AUART) and date range; confirm read-only access and authorization for table display.
2. Pull headers from AUFK, AFKO and AFPO (join on AUFNR); cross-check against COOIS output on a sample.
3. Resolve status from JEST joined to TJ02T; confirm the exact system status codes (CRTD, REL, TECO, CLSD) in TJ02T rather than assuming.
4. Read confirmations from AFRU and exclude reversed ones (STOKZ flag); sum yield and scrap per order.
5. Compare components: RESB requirement (BDMNG) vs withdrawn (ENMNG); list over- and under-consumption by material.
6. Reconcile AFPO-WEMNG with goods movements for the order (movement 101 minus 102); in S/4 use MATDOC, in ECC MKPF/MSEG.
7. Compute yield % = WEMNG / PSMNG and scrap % = PSAMG / PSMNG; flag orders outside the agreed tolerance.
8. Record assumptions, excluded order types and unresolved mismatches.

## Output
A per-order table (order, material, status, planned, delivered, scrap, yield %), a component variance list, a reconciliation summary with counts of mismatches, and a limitations note.

## Verify
- Total delivered quantity matches the goods-movement sum for the same orders.
- Order count equals the COOIS count for identical selection criteria.
- Reversed confirmations are excluded and no order has a negative net yield.
