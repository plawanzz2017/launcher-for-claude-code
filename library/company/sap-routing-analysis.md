---
name: sap-routing-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP routings and task lists: operations, work centers, standard values, lot-size ranges and capacity or lead-time impact. Use to validate routing data against production actuals."
keywords_th: ["วิเคราะห์ Routing SAP", "ขั้นตอนการผลิต", "Work center", "เวลามาตรฐาน", "ลำดับ operation", "ความจุเครื่องจักร", "ตรวจสอบ routing"]
keywords_en: ["routing analysis", "PLKO PLPO", "work center CRHD", "standard values VGW", "task list", "operation lead time", "CA03"]
related: ["sap-pp-analysis", "sap-bom-analysis", "capacity-planning", "production-planning"]
---
# sap-routing-analysis

## When to use
- Verify that standard times in routings match actual confirmed times.
- Find materials with no routing, expired routings, or operations on blocked work centers.
- Estimate lead time or capacity load for a given order quantity.

## When NOT to use
- Order-level quantity and status reconciliation: use `sap-pp-analysis`.
- Generic capacity modeling outside SAP data: use `capacity-planning`.

## Procedure
1. Confirm release (ECC or S/4HANA), plant, task list type (PLNTY) and key date.
2. Link material to routing through MAPL (MATNR, WERKS, PLNTY, PLNNR, PLNAL); list the group counters per material.
3. Read PLKO for status, validity and lot-size range, and PLPO for operations; sequences sit in PLAS.
4. Resolve work center from the operation to CRHD (ARBPL, WERKS); check capacity categories and the cost center/activity type link in CRCO.
5. Read standard values (VGW01 to VGW06) with their units (VGE01 to VGE06) and the base quantity BMSCH; normalize all to hours.
6. Operation time for quantity Q = setup + (Q / BMSCH) x run value; setup is per order, not per unit.
7. Compare to actuals from AFRU/AFVC for sampled orders; report the ratio and the spread, not a single order.
8. Flag missing control key (STEUS), missing standard values on costing-relevant operations, and overlapping validity.

## Output
A routing exception list, a standard-vs-actual time table per operation, and a lead-time or load estimate with stated assumptions.

## Verify
- Every flagged material has a MAPL entry that is valid on the key date.
- Units are normalized and a hand calculation of one operation matches the table.
- Work center IDs resolve in CRHD with no orphan operations.
