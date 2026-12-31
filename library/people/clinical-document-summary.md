---
name: clinical-document-summary
group: healthcare-life-sciences
description: "Summarizes authorized clinical documents (discharge summaries, notes, lab reports) into structured, source-linked overviews with identifiers masked. Use for education or admin review, not diagnosis."
keywords_th: ["สรุปเวชระเบียน", "สรุปเอกสารทางคลินิก", "สรุปใบรับรองแพทย์", "สรุปผลตรวจ", "ย่อ discharge summary", "ปกปิดข้อมูลผู้ป่วย", "สรุปประวัติการรักษา"]
keywords_en: ["discharge summary", "clinical note summarization", "SOAP note", "chart abstraction", "patient record summary", "de-identification"]
related: ["document-summarizer", "pii-redaction", "medical-terminology", "clinical-safety-review"]
---
# clinical-document-summary

## When to use
- Condensing a multi-page discharge summary into a structured one-page overview for a teaching case.
- Abstracting diagnoses, medications and key results from authorized records for a research data sheet.
- Preparing a handoff-style overview of a report for a reviewing clinician.

## When NOT to use
- Producing a diagnosis, treatment plan or dose recommendation: refer to a licensed clinician.
- Explaining lab values to a patient: use `lab-result-explanation`.

## Procedure
1. Confirm the user is authorized to use the document and the purpose; check data-protection rules that apply (for example Thai PDPA, or the institution's policy). Stop if authorization is unclear.
2. Mask direct identifiers (name, ID numbers, hospital number, address, phone, full dates) before further processing; keep a placeholder key only if the user needs re-linking.
3. Identify document type and section structure (history, exam, assessment, plan, medications, results).
4. Extract by section into fixed fields: chief complaint, diagnoses, procedures, medications with dose and unit as written, key results with units and reference ranges, follow-up.
5. Copy numbers, units and drug names exactly; never normalize, infer or fill missing values. Mark absent items as "not stated".
6. Expand abbreviations only when unambiguous; list ambiguous ones for clinician confirmation.
7. Add a source reference (page or section) after each extracted item.

## Output
Structured summary with fixed headings, source references, list of unclear or missing items, and a note that identifiers were masked.

## Verify
- Every medication, dose, unit and lab value matches the source character for character.
- No identifier remains in the summary.
- Nothing appears that is not in the source.

## Limits
This is a documentation aid, not clinical advice or a substitute for the original record. A qualified clinician must review before any use in care.
