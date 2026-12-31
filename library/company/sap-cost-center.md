---
name: sap-cost-center
group: erp-sap-enterprise-systems
description: "Analyze SAP cost centers: master data, hierarchy, line items, plan vs actual, allocation cycles and totals reconciliation. Use for CO cost center reporting and data checks."
keywords_th: ["วิเคราะห์ cost center SAP", "ศูนย์ต้นทุน", "ค่าใช้จ่ายตามแผนก", "แผน กับ จริง", "การปันส่วนต้นทุน", "โครงสร้าง cost center", "KSB1"]
keywords_en: ["cost center report", "CSKS CSKT", "COEP line items", "plan vs actual", "assessment cycle", "cost center hierarchy", "KSB1"]
related: ["sap-co-analysis", "profit-center-analysis", "budget-control", "variance-analysis"]
---
# sap-cost-center

## When to use
- Explain why a cost center's actual cost differs from plan for a period.
- Audit cost center master data: responsible person, validity, blocked flags, hierarchy placement.
- Trace allocations (assessment or distribution) into and out of a cost center.

## When NOT to use
- Product cost estimates and cost components: use `sap-product-costing`.
- Broader CO module analysis beyond cost centers: use `sap-co-analysis`.

## Procedure
1. Confirm release (ECC or S/4HANA), controlling area (KOKRS), fiscal year, period range, plan version and currency.
2. Read master data from CSKS and texts from CSKT; check validity (DATAB, DATBI) and flags.
3. Rebuild the hierarchy from the standard hierarchy set tables (SETHEADER, SETNODE, SETLEAF); confirm the set class for cost center groups.
4. Pull line items from COEP joined to COBK (ECC) or ACDOCA (S/4HANA, cost center field RCNTR); filter by value type to separate plan and actual, and confirm the codes in the system.
5. Reconcile line-item sums to the totals tables (COSP primary, COSS secondary) per period; ECC only.
6. Variance = actual - plan, split by cost element; separate primary from secondary (allocation) cost.
7. Trace allocation cycles (KSU5 assessment, KSV5 distribution) and compare sender totals to receiver totals; they must net to zero.
8. Compare a sample with KSB1 and note currency and version used.

## Output
A cost center table (period, cost element, plan, actual, variance), hierarchy roll-up, master data exceptions, and a reconciliation note.

## Verify
- Line-item totals equal the totals tables per period.
- Allocation sender and receiver amounts net to zero.
- Sampled figures match KSB1 for the same selection.
