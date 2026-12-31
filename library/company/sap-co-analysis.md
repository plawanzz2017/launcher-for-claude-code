---
name: sap-co-analysis
group: erp-sap-enterprise-systems
description: "Analyze SAP Controlling data: cost centers, internal orders, allocations, and CO-PA line items. Pick it for questions on COEP/COBK, cost element postings and variances."
keywords_th: ["วิเคราะห์ SAP CO", "ศูนย์ต้นทุน", "ใบสั่งภายใน", "การปันส่วนต้นทุน", "ต้นทุนจริงเทียบแผน", "profit center", "รายงาน CO"]
keywords_en: ["SAP CO", "cost center report", "COEP COBK", "internal order settlement", "assessment distribution", "plan vs actual", "CO-PA"]
related: ["sap-cost-center", "sap-fi-analysis", "profit-center-analysis", "variance-analysis"]
---
# sap-co-analysis

## When to use
- A cost center manager disputes actual costs and needs the line items behind a period total.
- Allocation cycles (assessment/distribution) must be traced from sender to receiver.
- Plan versus actual by cost element or order requires explanation of variances.

## When NOT to use
- Product cost estimates and cost components are the focus: use `sap-product-costing`.
- You need FI document or GL logic: use `sap-fi-analysis`.

## Procedure
1. Fix scope: controlling area (KOKRS), fiscal year, periods, version (plan version 0 is actual; confirm plan versions), cost centers or orders.
2. Identify the hierarchy: standard hierarchy of cost centers (CSSL/SETNODE tables, confirm via SE11) and the cost element categories (CSKB).
3. Pull line items from COEP with headers from COBK; join on KOKRS and BELNR; note value types (WRTTP: plan, actual).
4. Separate primary postings from secondary (allocations, activity allocation) using the cost element category.
5. Trace allocations: sender and receiver objects, cycle and segment, tracing indicator in COBK.
6. Reconcile CO totals to FI for cost-relevant accounts (real-time FI-CO reconciliation ledger if active; confirm).
7. Compute variance = actual - plan, and variance % = variance / plan, flagging plan = 0 cases.

## Output
A report with period totals by cost element and object, an allocation trace table, a variance table, and an FI-CO reconciliation note.

## Verify
- Sum of line items equals the totals shown by the standard CO report for the same version and periods.
- Allocations net to zero across senders and receivers within the cycle.
- Primary cost totals reconcile to FI expense accounts, with unexplained residuals listed.
