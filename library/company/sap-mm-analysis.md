---
name: sap-mm-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP Materials Management data: purchasing documents, goods movements, inventory valuation and invoice verification. Pick it for EKKO/EKPO, MSEG, MBEW questions."
keywords_th: ["วิเคราะห์ SAP MM", "ใบสั่งซื้อ SAP", "การเคลื่อนไหวสินค้า", "สต็อกคงเหลือ", "รับสินค้า GR", "ตรวจใบแจ้งหนี้ MIRO", "มูลค่าสินค้าคงคลัง"]
keywords_en: ["SAP MM", "purchase order history EKBE", "MSEG movement type", "stock valuation MBEW", "GR/IR clearing", "invoice verification", "MB51 MMBE"]
related: ["sap-master-data", "sap-pp-analysis", "inventory-optimization", "procurement-analysis"]
---
# sap-mm-analysis

## When to use
- A user needs PO items with ordered, received and invoiced quantities and open GR/IR balances.
- Stock quantity or value on a date must be derived and compared to a standard report.
- Material movements by movement type (101, 261, 601 etc.) must be analyzed for a plant.

## When NOT to use
- Production orders, BOMs and routings are the focus: use `sap-pp-analysis`.
- Sales order and delivery flow is the focus: use `sap-sd-analysis`.

## Procedure
1. Fix scope: plant (WERKS), storage location, material range, posting date range, company code.
2. Read PO headers/items from EKKO/EKPO and history from EKBE (BEWTP: E goods receipt, Q invoice receipt); join on EBELN, EBELP.
3. Read movements from MKPF/MSEG; apply debit/credit via SHKZG and movement type reversal pairs (e.g. 101/102).
4. Compute GR/IR open = sum(GR value) - sum(IR value) per PO item, noting delivery-completed and final-invoice flags.
5. For valuation, read MBEW (price control V/S, VERPR, STPRS, PEINH) and check quantity x price / price unit = value.
6. Reconstruct historical stock from current stock (MARD) by reversing later movements, or use period tables (MBEWH, confirm); do not read current stock for a past date.
7. Compare results with MB51, MMBE or MB5B for the same selections.

## Output
A dataset and summary: PO status table, movement summary by type, GR/IR open items, stock quantity and value by material/plant, plus a reconciliation to standard reports.

## Verify
- Reconstructed stock for a key date matches MB5B for sampled materials.
- Stock value on MBEW equals the inventory GL account balance within a stated tolerance.
- Reversal movements are netted and the price unit (PEINH) is applied correctly.
