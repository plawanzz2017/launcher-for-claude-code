---
name: financial-controls
group: finance-accounting-audit
description: "Design, document, and assess financial controls: segregation of duties, approval limits, reconciliations, and control deficiencies mapped to COSO. Pick for control review."
keywords_th: ["การควบคุมภายในทางการเงิน", "การแบ่งแยกหน้าที่", "วงเงินอนุมัติ", "ข้อบกพร่องของการควบคุม", "COSO", "ตารางความเสี่ยงและการควบคุม"]
keywords_en: ["segregation of duties", "COSO framework", "ICFR", "control deficiency", "key controls", "three-way match", "SoD conflict matrix"]
related: ["approval-matrix", "internal-audit", "approval-workflow", "audit-logging"]
---
# financial-controls

## When to use
- Reviewing whether the purchase-to-pay or payroll process has adequate segregation of duties.
- Documenting key controls and owners before an audit.
- Assessing user access conflicts in the finance system against a role matrix.

## When NOT to use
- Designing the approval limits table itself: use `approval-matrix`.
- Running an audit engagement with testing and reporting: use `internal-audit`.

## Procedure
1. Confirm the framework (for example COSO 2013 Internal Control - Integrated Framework) and the processes and entities in scope.
2. Map each process: initiate, authorize, record, custody, reconcile. Flag any one person who can do two or more incompatible steps.
3. Build a SoD conflict matrix of roles vs system permissions; export user-role assignments from the system and list conflicts.
4. Document key controls: objective, frequency, preventive or detective, manual or automated, owner, evidence.
5. Check specific controls: three-way match (PO, receipt, invoice) with tolerances, bank reconciliations signed within a set number of days, manual journal approval, vendor master change review.
6. Rate each gap by likelihood and impact, and classify as deficiency, significant deficiency, or material weakness only per the applicable definitions confirmed with the user.
7. Propose compensating or remediating controls with owners and dates.

## Output
A risk-and-control matrix, a SoD conflict report, a deficiency list with ratings, and a remediation plan.

## Verify
- Every key risk maps to at least one control.
- Conflict lists come from actual system exports, not role names alone.
- Each remediation has an owner and due date.

## Limits
This is a review aid, not an assurance opinion or professional advice. Deficiency classification and sign-off need a qualified auditor or accountant.
