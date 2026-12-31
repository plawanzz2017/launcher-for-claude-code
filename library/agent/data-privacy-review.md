---
name: data-privacy-review
group: ai-governance-enterprise-security
description: "Review a system, dataset or AI use for personal-data privacy: data flows, lawful basis, minimisation, retention, transfers, DPIA triggers. Use before processing personal data or sharing it with AI tools."
keywords_th: ["ตรวจสอบความเป็นส่วนตัว", "PDPA", "ข้อมูลส่วนบุคคล", "DPIA", "ฐานทางกฎหมาย", "ส่งข้อมูลไปต่างประเทศ", "ระยะเวลาเก็บข้อมูล", "ลดข้อมูลที่เก็บ"]
keywords_en: ["privacy impact assessment", "DPIA", "data flow mapping", "lawful basis", "data minimisation", "record of processing", "cross-border transfer"]
related: ["pii-detection", "pii-redaction", "data-governance", "compliance-mapping"]
---
# data-privacy-review

## When to use
- A team plans to send customer or patient data to an external LLM or analytics vendor.
- A new feature collects personal data and needs a DPIA-style review before launch.
- A data protection officer needs a record of processing activities (ROPA) entry drafted for an existing system.

## When NOT to use
- Finding or masking identifiers in files: use `pii-detection` or `pii-redaction`.
- Mapping obligations across many regulations: use `compliance-mapping`.

## Procedure
1. Describe the processing: purpose, data subjects, data categories, sensitive categories (health, biometric), sources, recipients, systems.
2. Draw the data flow: collection, storage, processing, sharing, deletion, including processors and sub-processors and their locations.
3. Identify the lawful basis per purpose under the applicable law (Thai PDPA and any other regime; exact sections to be confirmed by counsel) and whether consent is specific and withdrawable.
4. Test minimisation and purpose limitation: for each field, name the purpose or mark it for removal; check pseudonymisation or aggregation options.
5. Check retention and deletion: period per category, deletion mechanism, backup handling.
6. Check transfers and processors: contract terms, cross-border mechanism, vendor training-on-data settings.
7. Check data subject rights handling, access control, encryption and logging, and breach notification path.
8. Rate residual privacy risk and list required actions with owners.

## Output
A privacy review report: data-flow diagram description, ROPA-style table, findings with severity, required remediations and a DPIA-needed yes/no with reasoning.

## Verify
- Every personal-data field in the schema appears in the review with a purpose.
- Every recipient in the data flow has a contract or basis recorded.
- Retention periods are stated for each category, not left blank.

## Limits
Not legal advice. Lawful basis, transfer mechanisms and regulator notification must be confirmed by the data protection officer or qualified privacy counsel.
