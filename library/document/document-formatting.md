---
name: document-formatting
group: document-office-automation
description: "Applies consistent styles, numbering, margins, headers, tables and page setup to a document. Pick it when content is final and only look, layout and standards compliance need work."
keywords_th: ["จัดรูปแบบเอกสาร", "จัดหน้า", "ปรับฟอนต์", "ตั้งค่าหน้ากระดาษ", "จัดย่อหน้า", "ใส่เลขหัวข้อ", "จัดตาราง", "สารบัญอัตโนมัติ"]
keywords_en: ["format document", "apply styles", "page layout", "heading numbering", "fix margins", "table of contents", "header footer"]
related: ["document-editor", "template-manager", "document-quality-checker", "word-to-pdf"]
---
# document-formatting

## When to use
- A finished draft has mixed fonts, manual spacing and inconsistent headings that must match a style guide.
- A report needs numbered headings, a table of contents, page numbers and repeated table headers.
- A document must be reshaped to a required page setup (A4, margins, orientation per section) before export.

## When NOT to use
- Wording or data must change: use `document-editor`.
- Output is a brand-new document: use `document-creator`.

## Procedure
1. Obtain the style spec (font, size, line spacing, margins) or a reference file; if none exists, state the defaults you will apply.
2. Audit the file: list styles used, direct formatting overrides, empty paragraphs used as spacing, and manual numbering typed as text.
3. Map content to named styles (Heading 1-3, Body, Caption, Table); remove direct overrides instead of stacking new ones.
4. Link heading numbering to a multilevel list; replace typed numbers.
5. Set page setup per section: paper size, margins, orientation, header/footer, page-number field, different first page if required.
6. Format tables: header row repeat, no row splitting across pages, aligned numeric columns, consistent decimals.
7. For Thai content set the complex-script font and size as well as the Latin font.
8. Update all fields and compare page count and text before and after.

## Output
The reformatted file plus a short list of style decisions and anything that could not be matched to the spec.

## Verify
- Text content is identical before and after (formatting only changed).
- Style inventory shows no stray fonts or direct overrides.
- TOC, cross-references and page numbers are updated and no heading is orphaned at a page bottom.
