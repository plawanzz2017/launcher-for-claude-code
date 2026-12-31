---
name: compliance-mapping
group: ai-governance-enterprise-security
description: "Map AI systems and their controls to regulations and standards such as EU AI Act, ISO/IEC 42001, NIST AI RMF and PDPA, showing gaps and evidence. Pick it before audits."
keywords_th: ["จับคู่ข้อกำหนดกับมาตรการ", "PDPA กับ AI", "ISO 42001", "ช่องว่างด้านการปฏิบัติตามกฎ", "เตรียมตรวจสอบ audit", "ตารางควบคุมและหลักฐาน", "EU AI Act"]
keywords_en: ["control mapping matrix", "gap analysis", "NIST AI RMF", "ISO/IEC 42001", "EU AI Act risk class", "evidence register", "PDPA obligations"]
related: ["compliance-checklist", "ai-policy-design", "data-privacy-review", "ai-risk-assessment"]
---
# compliance-mapping

## When to use
- An audit or customer questionnaire asks how the company's AI systems meet ISO/IEC 42001 or NIST AI RMF.
- A new AI use case must be classified under the EU AI Act risk tiers or checked against Thai PDPA duties.
- Controls exist but nobody can show which requirement each one satisfies.

## When NOT to use
- Writing the AI policy itself: use `ai-policy-design`.
- A simple yes/no checklist for one regulation: use `compliance-checklist`.

## Procedure
1. Fix scope: list AI systems, owners, purposes, data categories, deployment regions and whether the company is provider or deployer. Applicability must be confirmed with legal.
2. Select the frameworks in force, and record the exact version and date of each text used.
3. Decompose each framework into atomic requirements with IDs (clause, article or function/category).
4. Build the matrix: requirement ID, system, control, control owner, evidence location, status (met, partial, gap, not applicable with reason).
5. Merge overlapping requirements across frameworks into one control where wording truly aligns, and keep both references.
6. Test evidence: open the artifact, check date, approver and that it covers this system, not a template.
7. Rate gaps by risk and effort, and assign remediation owners and target dates.
8. Set a review trigger for regulatory change, model change or new data source.

## Output
Compliance mapping workbook or document: scope register, requirement-to-control matrix with evidence links, gap register with owners and dates.

## Verify
- Every requirement row has a status, and every met status points to existing, dated evidence.
- Each not-applicable decision has a written reason and approver.
- Framework versions cited match the texts actually used.
