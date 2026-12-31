---
name: pii-detection
group: ai-governance-enterprise-security
description: "Find personal data (Thai national ID, phone, email, names, sensitive categories) in text, logs, or RAG corpora and measure detector precision and recall. Use before data reaches an LLM."
keywords_th: ["ตรวจจับข้อมูลส่วนบุคคล", "ค้นหา PII", "เลขบัตรประชาชน", "PDPA", "สแกนข้อมูลอ่อนไหว", "ข้อมูลส่วนบุคคลใน log"]
keywords_en: ["PII scanner", "sensitive data discovery", "DLP", "entity recognition", "personal data scan", "national ID checksum"]
related: ["pii-redaction", "data-privacy-review", "data-profiling", "document-classifier"]
---
# pii-detection

## When to use
- Scanning a support-ticket or chat-log export for Thai national IDs, phone numbers, and emails before it is sent to an LLM.
- Tagging chunks that contain personal data during RAG corpus ingestion.
- Measuring the recall of an existing regex or DLP scanner against a labeled sample.

## When NOT to use
- Masking or removing the values that were found: use `pii-redaction`.
- Judging lawful basis or running a DPIA: use `data-privacy-review`.

## Procedure
1. Confirm authorization, data owner, scope, and jurisdiction (Thai PDPA B.E. 2562, GDPR if applicable). Confirm with legal which categories count as sensitive.
2. Build an entity catalog: ID numbers, phone, email, address, name, financial, health, biometric, plus project-specific identifiers.
3. Assign a detector per type. Use regex plus checksum where one exists: the Thai national ID has 13 digits with a mod-11 check digit, and card numbers use Luhn. Use NER or dictionaries for names and addresses, with Thai word segmentation.
4. Normalize before matching: Unicode NFC, Thai digits to ASCII, strip zero-width characters, and tolerate spaces or hyphens inside numbers.
5. Add context keywords and a confidence score per hit, and set a threshold per entity.
6. Build a gold set stratified by source and language (Thai, English, mixed) that includes hard negatives such as order numbers and 13-digit non-IDs.
7. Compute per-entity precision, recall, and F1, and list the top false positives and misses. Sensitive types should favor recall.
8. Log findings as file, offset, type, and score. Never store the raw value; use a masked form or a keyed hash.

## Output
A detection report containing the entity catalog, detector configuration, a per-entity metrics table, a masked findings index, known gaps, and an audit trail of the run.

## Verify
- Checksum-valid and checksum-invalid sample IDs are classified differently.
- Thai-digit, spaced, and hyphenated variants are still detected.
- The findings log and report contain no raw personal data.
