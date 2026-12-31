---
name: sap-sd-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP Sales and Distribution data: sales orders, deliveries, billing, pricing conditions and document flow. Pick it for VBAK/VBAP, LIKP, VBRK, KONV questions."
keywords_th: ["วิเคราะห์ SAP SD", "ใบสั่งขาย", "ใบส่งของ", "ใบแจ้งหนี้ขาย", "เงื่อนไขราคา", "document flow", "ยอดขายค้างส่ง"]
keywords_en: ["SAP SD", "sales order VBAK VBAP", "delivery LIKP LIPS", "billing VBRK VBRP", "pricing condition KONV", "VBFA document flow", "backorder"]
related: ["sap-master-data", "sap-mm-analysis", "revenue-analysis", "pricing-strategy"]
---
# sap-sd-analysis

## When to use
- A user wants open sales orders, delivered-not-billed items or backorders for a sales organization.
- A billing amount differs from the expected price and the pricing condition chain must be traced.
- Revenue by customer, material or period must be derived from billing documents.

## When NOT to use
- Purchasing and inventory flows are the focus: use `sap-mm-analysis`.
- Ledger-level revenue reconciliation is the goal: use `sap-fi-analysis`.

## Procedure
1. Fix scope: sales organization (VKORG), distribution channel, division, document dates, document categories.
2. Read orders from VBAK/VBAP, deliveries from LIKP/LIPS, billing from VBRK/VBRP; link them through VBFA (VBELV/POSNV to VBELN/POSNN with VBTYP_N).
3. Compute open quantity = order quantity - delivered quantity (confirm rejection reason ABGRU and delivery status LFSTK/GBSTK).
4. For pricing, read conditions from KONV (KNUMV from the document header; confirm table in the release, as some releases/HANA differ) with KSCHL, KBETR, KWERT.
5. Exclude cancelled billing documents (FKSTO) and handle credit memos by billing category (VBTYP) sign.
6. Convert currencies and units consistently (NETWR vs net value in company currency; KURRF exchange rate).
7. Reconcile billed totals to FI revenue accounts via the accounting document reference (VBRK-BELNR).

## Output
A report with document-flow listing, open-order and delivered-not-billed lists, pricing waterfall per sample item, revenue summary by dimension, and a reconciliation to FI.

## Verify
- Billed net value per period matches posted revenue in FI after cancellations and credit memos.
- The sum of conditions in KONV reproduces the item net value for sampled documents.
- Document flow has no duplicated items from joins without POSNR keys.
