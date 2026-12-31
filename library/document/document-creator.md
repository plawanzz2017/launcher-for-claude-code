---
name: document-creator
group: document-office-automation
description: "Builds a new business or technical document from a brief: audience, outline, headings, tables and styles. Pick it when starting from scratch rather than editing an existing file."
keywords_th: ["สร้างเอกสาร", "ร่างเอกสาร", "เขียนรายงาน", "ทำเอกสารใหม่", "สร้างไฟล์ Word", "จัดทำคู่มือ", "ร่างหนังสือ"]
keywords_en: ["draft document", "generate report", "create manual", "document outline", "write specification", "new Word file"]
related: ["document-editor", "document-formatting", "report-writer", "template-manager"]
---
# document-creator

## When to use
- The user gives a brief (topic, audience, purpose) and wants a new report, SOP, proposal or technical spec.
- A source file or notes must be turned into a structured document with numbered headings and tables.
- A document must follow a given house template, font or page setup from the start.

## When NOT to use
- An existing file only needs changes: use `document-editor`.
- Only styling or layout of finished text is needed: use `document-formatting`.

## Procedure
1. Confirm document type, reader, language (Thai/English) and length; list any missing inputs rather than guessing.
2. Check whether a template or style guide exists; if so, reuse its named styles (Heading 1-3, Table Grid, Caption) instead of direct formatting.
3. Write the outline first: numbered headings, purpose of each section, planned tables and figures. Get the outline accepted when scope is unclear.
4. Draft content per section; keep every number, name, date and unit traceable to a source given by the user and mark unknowns as TBC.
5. Build with styles, not manual spacing: auto-numbered headings, table header rows set to repeat, captions, and a TOC field when over about 5 pages.
6. For Thai text, set a Thai-capable font on both ascii and complex-script runs, and check line breaking.
7. Save into the project's docs folder under a clear versioned filename.
8. Re-read the whole file and list what the reviewer must confirm.

## Output
The finished document file, plus a short review list: assumptions, TBC items, and sources used per section.

## Verify
- Every heading in the outline exists once, in order, and the TOC matches.
- Names, figures, dates and totals equal the source values; table sums recompute correctly.
- Fonts, numbering and table styles are uniform; no unfilled placeholders remain.
