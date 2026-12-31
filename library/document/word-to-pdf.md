---
name: word-to-pdf
group: document-office-automation
description: "Exports Word documents to PDF with fields updated, fonts embedded, bookmarks and optional PDF/A, and a check that layout survived. Pick it for final distribution copies."
keywords_th: ["แปลง Word เป็น PDF", "docx เป็น PDF", "ส่งออก PDF", "บันทึกเป็น PDF", "ทำ PDF ส่งลูกค้า", "แปลงไฟล์หลายไฟล์", "PDF/A"]
keywords_en: ["docx to PDF", "export Word as PDF", "save as PDF", "batch convert", "headless conversion", "PDF/A export", "preserve layout"]
related: ["pdf-creator", "document-formatting", "pdf-editor", "pdf-to-word"]
---
# word-to-pdf

## When to use
- A finished .docx must be sent to a client or archived as a fixed-layout PDF.
- A folder of Word files needs batch conversion with consistent settings.
- The PDF must keep a clickable TOC, bookmarks from headings and embedded Thai fonts.

## When NOT to use
- The PDF needs to be generated from data without Word: use `pdf-creator`.
- The Word file still needs layout cleanup: use `document-formatting` first.

## Procedure
1. Confirm the source files, output folder and whether PDF/A, bookmarks or tagged PDF are required.
2. Check the source: accept or reject tracked changes and comments as instructed, update all fields (TOC, page numbers, cross-references), and note fonts used.
3. Verify every font, especially Thai fonts, is available on the converting machine; a substituted font changes line breaks and pagination.
4. Choose a converter (Word automation on Windows, or LibreOffice headless if available; confirm which exists) and convert to a new folder, not beside the originals.
5. Set options: headings to bookmarks, embed fonts, image compression, document properties.
6. Compare page count with the Word pagination and inspect pages that have tables, floating images or section breaks.
7. For batches, log each file with status and error.

## Output
The PDF file(s) plus a conversion log: source, output, page count, fonts embedded, warnings.

## Verify
- Fonts are embedded and Thai text shows no missing glyphs.
- Page count, TOC page numbers and table breaks match the Word layout.
- No tracked changes, comments or hidden text leak into the PDF unless requested.
