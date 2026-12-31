---
name: crm-data-quality
group: sales-marketing-crm
description: "Audit and clean CRM lead, contact and account data: dedupe, normalize, validate emails and phones, and check consent flags before a campaign or migration."
keywords_th: ["ข้อมูลซ้ำใน CRM", "ทำความสะอาดข้อมูลลูกค้า", "ตรวจสอบคุณภาพข้อมูลลูกค้า", "รวมรายชื่อซ้ำ", "ตรวจอีเมลไม่ถูกต้อง", "ความยินยอม PDPA", "ข้อมูลลูกค้าเก่าตกค้าง"]
keywords_en: ["crm deduplication", "contact data hygiene", "duplicate leads merge", "email validation", "field completeness", "consent audit", "salesforce hubspot export"]
related: ["data-cleansing", "data-profiling", "spreadsheet-cleaner", "data-privacy-review"]
---
# crm-data-quality

## When to use
- A Salesforce or HubSpot export must be deduplicated before an email campaign or a CRM migration.
- You need field completeness, email validity and stale-record rates for a leads or contacts table.
- A marketing list must be checked for opt-in and unsubscribe status before sending.

## When NOT to use
- Generic spreadsheet tidying with no CRM meaning: use `spreadsheet-cleaner`.
- Ranking leads by buying likelihood: use `lead-scoring`.

## Procedure
1. Confirm the CRM, the object (Lead, Contact, Account), export date, row count, primary key and which system is the source of truth.
2. Profile every field: null rate, distinct count, format pattern. Completeness = non-null rows / total rows.
3. Normalize: trim, lowercase emails, convert phones to E.164 (Thai numbers: +66 and drop the leading 0), strip company suffixes such as Co., Ltd. and บริษัท จำกัด for matching.
4. Dedupe: exact match on normalized email, then fuzzy match on name plus company (Jaro-Winkler or Levenshtein). Confirm the threshold with the user and send the borderline band to manual review instead of auto-merging.
5. Validate: email syntax, role addresses (info@, sales@), prior hard bounces. Run MX or SMTP checks only if the user authorizes them.
6. Check consent: opt-in timestamp, source and lawful basis under PDPA per contact. Move unsubscribed or no-consent rows to a suppression list.
7. Define survivor rules for merges (most recent activity, then most complete) and propose them without writing to the production CRM.

## Output
A data-quality report with a per-field metrics table, a duplicate-cluster file with match scores and proposed survivors, a suppression list, and a fix backlog ranked by impact.

## Verify
- Rows in = clean + merged-away + suppressed, with no unexplained difference.
- Manually inspect a sample of 20 merged clusters for false merges.
- Re-profile the output: metrics improved and no consent flag was lost.
