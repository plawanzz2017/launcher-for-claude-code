---
name: records-management
group: hr-legal-administration
description: "Designs record classification, retention schedules, filing rules and disposal review for HR, legal and admin records, flagging personal data. Use when setting or auditing how records are kept."
keywords_th: ["จัดการเอกสารและบันทึก", "ระยะเวลาการเก็บเอกสาร", "ตารางอายุการเก็บ", "จัดหมวดหมู่เอกสาร", "ทำลายเอกสาร", "แฟ้มประวัติพนักงาน", "ทะเบียนเอกสาร"]
keywords_en: ["records retention schedule", "records classification", "disposal review", "file plan", "legal hold", "personnel files"]
related: ["document-indexing", "data-governance", "pii-redaction"]
---
# records-management

## When to use
- An HR department needs a retention schedule for personnel files, payroll records and recruitment data.
- Legal asks which records must be frozen because of a dispute or investigation.
- An office move or digitisation project needs a file plan and naming convention.

## When NOT to use
- Only retention periods for one document set: use `document-retention`.
- Redacting personal data in a given file: use `pii-redaction`.

## Procedure
1. Inventory record series: owner, medium, location, volume, sensitivity; work from supplied lists only.
2. Classify each series (for example employment, financial, contractual, corporate) and mark personal or sensitive data.
3. For each series, identify the retention trigger (end of employment, contract expiry, fiscal year end) and the legal or business source for the period; leave the period as TO CONFIRM where no source is supplied, since Thai accounting, labour, tax and PDPA periods must be verified.
4. Define legal hold: who can issue, how affected series are suspended from disposal, how it is released.
5. Set filing rules: folder structure, naming convention such as series_year_ref, version control, access roles by need-to-know.
6. Define the disposal workflow: candidate list, owner review, legal check, written approval, certificate of disposal. This skill produces the list only; nothing is destroyed without the owner's explicit approval.
7. Plan periodic review and audit sampling.

## Output
A retention schedule table (series, owner, trigger, period, source, medium, sensitivity, disposal action), a file plan, a legal-hold procedure and a disposal candidate list pending approval.

## Verify
- Every series has a trigger, a period or an explicit TO CONFIRM, and a source.
- No disposal candidate is under a legal hold.
- Personal-data series have a stated purpose and access restriction.

## Limits
Retention periods and privacy duties are legal questions; qualified counsel or the data protection officer must confirm them. This output is not legal advice.
