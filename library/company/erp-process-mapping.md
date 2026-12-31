---
name: erp-process-mapping
group: erp-sap-enterprise-systems
description: "Maps an ERP business process end to end across modules, tables, fields, and approvals, with business rules and reconciliation points. Use for as-is documentation or interface scoping."
keywords_th: ["แผนผังกระบวนการ ERP", "แมปโปรเซส SAP", "ขั้นตอนงาน ERP", "เอกสารต่อเนื่อง", "ตาราง ฟิลด์ โมดูล", "business rule ERP", "ผัง order to cash", "ผัง procure to pay"]
keywords_en: ["process flow ERP", "order to cash", "procure to pay", "document flow", "as-is process", "SAP transaction codes", "cross-module integration", "process documentation"]
related: ["business-process-modeling", "sap-table-discovery", "bpmn-generator", "erp-data-validation"]
---
# erp-process-mapping

## When to use
- Documenting an as-is Procure-to-Pay flow (purchase requisition → PO → goods receipt → invoice verification → payment) across MM, FI and AP, with the tables and fields touched at each step.
- Scoping an interface or migration where you must know which documents, status fields and approvals link Sales Order, Delivery, Billing and FI posting in an Order-to-Cash chain.
- Preparing requirements for an ERP rollout or change, where each business rule must trace to a module, transaction, table and field.

## When NOT to use
- For drawing a notation-only diagram with no system detail, use `bpmn-generator` or `business-process-modeling`.
- For locating unknown tables or extracting data, use `sap-table-discovery` or `sap-data-extraction`.

## Procedure
1. Confirm scope with the user: process name, start and end events, company codes/plants/organizational units, ERP product and release (confirm, do not assume).
2. List the modules involved and the transactions or programs used at each step; mark manual versus automated steps and the role performing each.
3. For each step, record header and item tables, key fields, and status fields that signal completion. Use the document-flow link tables (for SAP, e.g. VBFA for SD, EKBE for PO history) only after confirming them in the target system.
4. Capture business rules explicitly: approval thresholds, release strategies, pricing and tax determination, account determination, tolerance limits, and the condition under which each applies.
5. Map master data dependencies (material, vendor, customer, cost center, GL account) and which step reads versus creates them.
6. Identify FI/CO postings generated per step: debit/credit accounts, document types, and reconciliation points between subledger and GL.
7. Mark exceptions: reversals, cancellations, partial deliveries, returns, blocked invoices, and who handles each.
8. Record authorization objects or roles needed per step, assumptions, and open items needing confirmation.

## Output
A process map document with: a numbered step table (step, role, module, transaction, tables/fields, business rule, posting impact), a document-flow diagram or list, a master data dependency list, an exceptions section, and an open-items/assumptions list.

## Verify
- Every step has an owner, a system object (transaction or table) and a defined start and end state with no orphan steps.
- Subledger totals tie to GL control account balances for a sample period, and document counts match across linked steps.
- Table and field names were confirmed against the actual system or data dictionary, and authorizations were reviewed for segregation of duties.
