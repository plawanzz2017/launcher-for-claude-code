---
name: document-quality-checker
group: document-office-automation
description: "Audit a Word/PDF document against its style spec for structure, numbering, cross-references, figures, name and number consistency. Use before release or sign-off, not for rewriting."
keywords_th: ["ตรวจเอกสาร", "ตรวจทานเอกสาร", "ตรวจรูปแบบเอกสาร", "ตรวจความสม่ำเสมอ", "ตรวจคำผิด", "ตรวจสารบัญ", "เช็คเลขหน้า"]
keywords_en: ["document proofreading", "style guide compliance", "QA review", "cross-reference check", "consistency audit", "pre-release checklist", "formatting audit"]
related: ["document-formatting", "document-comparison", "document-editor", "presentation-quality-checker"]
---
# document-quality-checker

## When to use
- A report or proposal is about to be sent out and must match the company template or a customer's format requirement.
- A long document (50+ pages) has been edited by several people and heading numbers, table captions or the TOC may have drifted.
- Figures in the body text must agree with the tables, appendix or an attached spreadsheet.

## When NOT to use
- The user wants content rewritten or reformatted rather than checked: use `document-editor` or `document-formatting`.
- The task is to diff two versions of the same file: use `document-comparison`.

## Procedure
1. Identify the governing spec (template, style guide, customer format) and the exact file version; if none exists, ask for one rather than assuming.
2. Extract the heading structure and confirm real styles (Heading 1-3) are used instead of manual bold; check numbering for gaps or duplicates (e.g. 3.2 followed by 3.4).
3. Check fields: TOC and list of figures/tables up to date, cross-references and bookmarks resolve, captions numbered in sequence, no "Error! Reference source not found".
4. Cross-check numbers: totals in tables against text, units, decimal separators, dates; flag mixed Buddhist (พ.ศ.) and Gregorian (ค.ศ.) years.
5. Check names: people, company, product, defined terms and abbreviations (expanded on first use) are spelled identically throughout.
6. Inspect formatting: fonts and Thai/English font fallback, margins, headers/footers, page numbering, leftover tracked changes, comments, hidden text and author metadata.
7. Rate each finding by severity (blocker, major, minor) and propose a fix without editing the source.

## Output
A findings table (ID, location by page/section, category, issue, severity, suggested fix) plus a short pass/fail summary and a list of items needing human review. The source file is left unchanged.

## Verify
- Reopen 5 random findings and confirm the location and issue are real.
- Finding counts per category sum to the total in the summary.
- Re-run the number and TOC checks once more; a second pass should add no blockers.
