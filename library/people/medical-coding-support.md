---
name: medical-coding-support
group: healthcare-life-sciences
description: "Support medical coding review: map documented diagnoses and procedures to candidate ICD codes and flag documentation gaps. Use for coder-assist, audit prep and training, never final code assignment."
keywords_th: ["รหัสโรค", "ICD-10", "การให้รหัสวินิจฉัย", "ตรวจสอบรหัส", "เวชระเบียน", "Thai DRG", "ผู้ให้รหัส"]
keywords_en: ["ICD-10 coding", "procedure codes", "coding audit", "principal diagnosis", "documentation query", "DRG grouping", "code validation"]
related: ["medical-terminology", "healthcare-workflow", "clinical-document-summary", "document-quality-checker"]
---
# medical-coding-support

## When to use
- A coder wants candidate ICD diagnosis codes with the supporting phrases from a de-identified discharge summary.
- An audit needs a sample of records checked for specificity, sequencing and unsupported codes.
- Training material is needed to explain why a principal diagnosis was chosen.

## When NOT to use
- Plain-language explanation of clinical terms: use `medical-terminology`.
- Summarising a chart without coding: use `clinical-document-summary`.

## Procedure
1. Confirm the code set and edition in force at the facility (for example ICD-10-TM for diagnoses, and the procedure classification used locally) and the grouper version for any Thai DRG step; do not assume.
2. Confirm the record is de-identified or that access is authorised.
3. Extract documented diagnoses, procedures, laterality, acuity and complications, quoting the source sentence for each.
4. Map each item to a candidate code using the alphabetic index first, then verify in the tabular list including inclusion, Excludes and code-first notes.
5. Select the principal diagnosis by the official definition (condition established after study to be chiefly responsible for admission) and sequence secondary codes.
6. Flag documentation gaps as non-leading query suggestions (missing specificity, conflicting entries) for the clinician.
7. Check combinations for edit conflicts, age or sex mismatches and unspecified codes where a specific one is supported.

## Output
A table: documented term, source quote, candidate code, rule or note applied, confidence, and a list of open queries for the coder or clinician.

## Verify
- Every code has a quoted source phrase in the record.
- Each code exists in the confirmed edition and passes Excludes checks.
- Principal diagnosis and sequence match the facility's coding guideline.

## Limits
Not professional coding or billing advice. Final code assignment, claims and DRG submission must be done and approved by a certified coder under the facility's policy; clinical content must be confirmed by the treating clinician.
