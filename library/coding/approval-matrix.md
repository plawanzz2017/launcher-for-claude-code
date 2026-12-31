---
name: approval-matrix
group: hr-legal-administration
description: "Designs a delegation-of-authority approval matrix with thresholds, approver levels and segregation of duties. Use when defining who may approve what in HR, contract or admin processes."
keywords_th: ["ตารางอำนาจอนุมัติ", "ลำดับขั้นการอนุมัติ", "วงเงินอนุมัติ", "มอบอำนาจ", "ผู้มีอำนาจลงนาม", "แบ่งแยกหน้าที่"]
keywords_en: ["delegation of authority", "DoA matrix", "approval thresholds", "signing authority", "segregation of duties", "RACI approvals"]
related: ["approval-workflow", "human-approval-gate", "financial-controls", "access-control-design"]
---
# approval-matrix

## When to use
- Defining who can approve leave exceptions, hiring, salary changes, contracts and expenses, and up to what amount.
- Reconciling an old approval table with a new org structure or authorized-signatory list.
- Auditing whether the same person can request and approve the same transaction.

## When NOT to use
- Modeling the step-by-step routing of one process: use `approval-workflow`.
- Controlling system permissions and roles: use `access-control-design`.

## Procedure
1. Collect the sources of authority: articles of association, board resolutions, registered signatories, and company policy. Quote each source per row.
2. List decision types (e.g., hire, termination, contract signing, purchase, policy exception) and the unit of measure (amount, headcount, contract term).
3. Set threshold bands, with no gaps or overlaps: band n upper limit = band n+1 lower limit; mark whether limits are inclusive.
4. Assign roles per band as Recommend / Approve / Informed. Exactly one Approve per decision and band.
5. Apply segregation of duties: requester, reviewer and approver must be different people, and the approver must not report to the requester in an upward conflict.
6. Define the delegate rule for absence: the delegate's authority is capped at their own level, with a time limit.
7. Define escalation for conflicts of interest and for amounts above the top band.
8. Present the matrix with effective date, owner and review cycle.

## Output
A matrix table (decision, band, recommender, approver, informed, source of authority), a delegate and escalation rule, and a list of conflicts found.

## Verify
- The bands cover every amount from 0 to the maximum with no gap or overlap.
- Each row has exactly one approver and a cited source of authority.
- No role can both request and approve the same decision.

## Limits
The authority to sign for a company is a legal matter. Counsel and the board must confirm it. This output is a draft and not legal advice.
