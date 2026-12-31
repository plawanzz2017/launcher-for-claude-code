---
name: pdf-creator
group: document-office-automation
description: "Generates a new PDF from content or data with controlled page layout, embedded fonts including Thai, tables and bookmarks. Pick it for PDFs built directly, not converted from Word."
keywords_th: ["สร้าง PDF", "ทำไฟล์ PDF", "ออกรายงาน PDF", "สร้างใบเสนอราคา PDF", "สร้างฟอร์ม PDF", "PDF ภาษาไทย", "ฝังฟอนต์"]
keywords_en: ["generate PDF", "build PDF", "PDF report", "embed fonts", "PDF bookmarks", "PDF/A", "invoice PDF"]
related: ["word-to-pdf", "pdf-editor", "document-creator", "report-writer"]
---
# pdf-creator

## When to use
- A report, invoice, certificate or datasheet must be produced as a PDF straight from data or text.
- Output needs precise layout: fixed page size, headers/footers, page numbers, bookmarks, tables spanning pages.
- Thai or mixed-language content must render correctly with embedded fonts.

## When NOT to use
- A Word file already exists and just needs exporting: use `word-to-pdf`.
- An existing PDF must be changed: use `pdf-editor`.

## Procedure
1. Confirm page size, orientation, margins, language, and whether archival (PDF/A) or accessibility tagging is required.
2. Pick a generation route (for example reportlab, WeasyPrint from HTML/CSS, or LaTeX) and confirm it is available in the environment before using it.
3. Choose fonts with Thai glyph coverage and embed them; never rely on system fallback.
4. Lay out content as flowables or HTML sections; set table header repetition and prevent splitting of key rows.
5. Add document metadata (title, author, language) and bookmarks matching headings.
6. Generate to a new path; do not overwrite inputs.
7. Render pages to images or extract text to inspect the result.

## Output
The PDF file, plus a note listing fonts embedded, page count, metadata set, and generator used.

## Verify
- Every font is embedded and Thai characters, including vowel and tone marks, render without boxes.
- No text is clipped at margins and tables continue correctly across pages.
- Totals, names and dates in the PDF match the input data.
