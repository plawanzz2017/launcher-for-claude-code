---
name: document-editor
group: document-office-automation
description: "Edits an existing document's content with traceable changes: rewrite, restructure, correct facts, update tables. Pick it when a source file already exists and must keep its structure."
keywords_th: ["แก้ไขเอกสาร", "ปรับปรุงเอกสาร", "แก้ไฟล์ Word", "ตรวจแก้เนื้อหา", "อัปเดตเอกสาร", "แก้ไขสัญญา", "track changes"]
keywords_en: ["edit document", "revise draft", "tracked changes", "update content", "proofread", "redline"]
related: ["document-formatting", "document-comparison", "document-merger", "document-quality-checker"]
---
# document-editor

## When to use
- A user hands over a .docx and asks for specific wording, figure or section changes.
- A document needs updating for a new version (new dates, prices, names) while keeping layout.
- Edits must be shown as tracked changes or comments so a reviewer can accept or reject them.

## When NOT to use
- The document does not exist yet: use `document-creator`.
- Only fonts, margins or style cleanup are requested: use `document-formatting`.

## Procedure
1. Ask which sections or pages are in scope; do not read or alter the rest.
2. Work on a copy; never overwrite the original. Record its name and last-modified date.
3. Inventory structure first: styles in use, numbering, tables, fields, headers/footers, comments, existing tracked changes.
4. Make each edit at run level so character formatting survives; prefer tracked changes (w:ins / w:del) when the user needs review.
5. When a figure changes, search the whole file for every other occurrence, including tables, headers, footers and captions.
6. Refresh fields (TOC, page numbers, cross-references) after structural edits.
7. Produce a change list: location, before, after, reason.

## Output
The edited copy of the file plus a change list table (location, old text, new text, reason) and open questions.

## Verify
- A diff against the original shows only the listed changes.
- Every changed figure or name is consistent everywhere it appears.
- The file opens cleanly, with no broken numbering, lost images or stale TOC.
