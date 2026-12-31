---
name: compliance-checklist
group: hr-legal-administration
description: "Builds a traceable compliance checklist for HR, legal or admin duties from supplied policies and legal context, with owner and evidence per item. Pick it to audit-prepare a process."
keywords_th: ["เช็กลิสต์ compliance", "ตรวจสอบการปฏิบัติตามกฎหมาย", "รายการตรวจสอบนโยบาย", "ข้อกำหนดทางกฎหมาย", "เตรียมรับตรวจ", "PDPA เช็กลิสต์", "กฎหมายแรงงาน"]
keywords_en: ["compliance checklist", "regulatory obligations", "audit readiness", "control evidence", "obligation register", "gap check"]
related: ["compliance-mapping", "hr-policy-drafting", "internal-audit", "data-privacy-review"]
---
# compliance-checklist

## When to use
- A team must prepare for an internal or external audit of an HR process such as onboarding records or working-hours handling.
- A new or amended law or internal policy needs to be turned into checkable items with owners.
- An administration unit wants a periodic self-check of contracts, licences and notices.

## When NOT to use
- Mapping one control set to several frameworks: use `compliance-mapping`.
- Drafting the policy text itself: use `hr-policy-drafting`.

## Procedure
1. Fix the scope: entity, jurisdiction, process and period. Confirm which statutes apply (for Thailand, candidates are the Labour Protection Act B.E. 2541 and the PDPA B.E. 2562); name anything unconfirmed instead of assuming.
2. List the source documents supplied (policy, contract template, regulation text) and cite clause numbers only from them.
3. Split each source into one atomic obligation per row: obligation, source clause, applies-to, frequency, owner role.
4. Define the evidence expected per row (signed form, log, system report) and its storage location.
5. Score status as Met / Partial / Not met / Not assessed; never default to Met when evidence is missing.
6. Flag items touching personal data and mask identifiers in the output.
7. Rank gaps by impact (legal penalty, employee harm) and likelihood, then propose remediation owners and dates for approval.

## Output
A table with columns: ID, obligation, source clause, owner, evidence, status, gap, remediation, due date. Add a one-paragraph summary of open gaps and assumptions to confirm.

## Verify
- Every row cites a clause that actually exists in the supplied source.
- No row is marked Met without a named evidence item.
- Counts of Met/Partial/Not met sum to the total rows.

## Limits
This is a working draft, not legal advice. Applicability of laws, penalties and interpretation must be confirmed by qualified counsel or the responsible compliance officer before use.
