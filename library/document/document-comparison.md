---
name: document-comparison
group: document-office-automation
description: "Compare two versions of a Word or PDF document clause by clause and report added, deleted, moved and changed text, flagging numbers, dates and party names. Use for redlines."
keywords_th: ["เปรียบเทียบเอกสาร", "เทียบเวอร์ชัน", "หาจุดที่แก้ไข", "redline", "ต่างกันตรงไหน", "เทียบสัญญา", "ตรวจแก้ไขเอกสาร"]
keywords_en: ["diff documents", "redline", "version compare", "track changes", "clause diff", "revision comparison", "change summary", "baseline vs revised"]
related: ["policy-comparison", "contract-review", "document-quality-checker", "document-editor"]
---
# document-comparison

## When to use
- A counterparty returns a contract draft and you need every changed clause listed.
- Two versions of a policy or SOP must be reconciled before approval.
- You must prove that a re-issued PDF changed only the pages claimed.

## When NOT to use
- You need to judge legal risk of the changes: use `contract-review`.
- You are comparing meaning across different policies, not versions of one: use `policy-comparison`.

## Procedure
1. Fix which file is baseline and which is revised; record file names, dates and hashes.
2. Normalize both: accept or list existing tracked changes, drop headers, footers and page numbers, apply Unicode NFC, collapse whitespace.
3. Extract structure: headings, numbered clauses, tables, footnotes; text from scanned pages needs OCR first.
4. Align by clause number first, then fuzzy match unmatched blocks (difflib SequenceMatcher ratio, with a stated threshold such as 0.8).
5. Diff at word level; Thai has no spaces, so use a Thai word tokenizer (confirm one is available) or character-level diff.
6. Classify each change: added, deleted, moved, modified, formatting-only. Mark changes to numbers, dates, amounts, party names and defined terms as high priority.
7. Compare tables cell by cell, keyed by row label.
8. Produce the redline and a change table.

## Output
A change log table (location, old text, new text, type, priority) plus a redline document, and a count of changes per type.

## Verify
- Applying the change log to the baseline reproduces the revised text.
- Every number and date in the revised file appears in the log if it differs from the baseline.
- Moved clauses are not reported as a delete plus an add.
