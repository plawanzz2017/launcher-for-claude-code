---
name: pii-redaction
group: ai-governance-enterprise-security
description: "Mask, tokenize, or remove personal data in text, logs, prompts, and documents so output is safe to share or send to an LLM. Use after detection when values must be neutralized."
keywords_th: ["ปกปิดข้อมูลส่วนบุคคล", "ลบข้อมูล PII ออกจากเอกสาร", "มาสก์เลขบัตร", "ทำให้ข้อมูลไม่ระบุตัวตน", "ปิดบังข้อมูลก่อนส่ง AI", "pseudonymization"]
keywords_en: ["data masking", "tokenization", "anonymization", "pseudonymization", "scrubbing", "sanitize prompts"]
related: ["pii-detection", "data-privacy-review", "secrets-management", "audit-logging"]
---
# pii-redaction

## When to use
- Stripping IDs, phones, and emails from transcripts before they go into an LLM prompt or a shared dataset.
- Scrubbing personal data from application logs before they ship to a log platform.
- Producing a redacted copy of a document set for an external reviewer.

## When NOT to use
- Only locating personal data with no change to it: use `pii-detection`.
- Producing the final redacted PDF file itself with layout handling: use `anthropic-skills:pdf` together with this skill.

## Procedure
1. Confirm authorization and decide the target: irreversible removal, or reversible pseudonymization with a token vault under restricted access.
2. Take the detection findings as input and re-check their coverage per entity type.
3. Choose a technique per type: full mask, partial mask (last 4 digits), suppression, generalization (age band, province), format-preserving token, or keyed HMAC. Never use an unkeyed hash on low-entropy values such as phone or ID numbers, since it can be brute-forced.
4. Keep pseudonyms consistent within a dataset when joins are needed, and different across datasets to prevent linkage.
5. Resolve overlapping spans longest-first and apply replacements from the end of the string backward so offsets stay valid.
6. For files, remove the underlying text, not just a black overlay, and strip metadata (document properties, EXIF, comments, tracked changes).
7. Re-run the detector on the redacted output as a residual scan, and test that the downstream task still works.
8. Record counts per entity type and the vault access policy in the audit trail.

## Output
The redacted dataset or documents, a redaction policy table (entity, technique, reversibility), residual-scan results, and an audit record without raw values.

## Verify
- The residual scan finds zero hits above threshold.
- Text extraction from a redacted PDF or DOCX does not recover the original values.
- Tokens are deterministic where joins are required and the vault is not readable by the consuming system.
