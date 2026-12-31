---
name: pdf-to-word
group: document-office-automation
description: "Converts a PDF into an editable Word file, rebuilding headings, lists and tables and flagging layout loss. Pick it when the user needs to edit PDF content in .docx."
keywords_th: ["แปลง PDF เป็น Word", "PDF เป็น docx", "แก้ไขไฟล์ PDF ใน Word", "แปลงไฟล์เอกสาร", "ทำ PDF ให้แก้ได้", "PDF สแกนเป็น Word"]
keywords_en: ["PDF to docx", "convert PDF to Word", "editable PDF", "reconstruct layout", "pdf2docx", "reflow text"]
related: ["pdf-extractor", "ocr-document", "document-editor", "word-to-pdf"]
---
# pdf-to-word

## When to use
- A supplier or client sent only a PDF and the user must edit the text in Word.
- A PDF contract or form with tables must become a .docx for redlining.
- A multi-page report must be reflowed into styled headings and lists rather than positioned text boxes.

## When NOT to use
- The user only wants data out of the PDF: use `pdf-extractor`.
- The PDF is a scan without a text layer: run `ocr-document` first.

## Procedure
1. Ask which pages to convert and whether exact visual fidelity or clean editability matters more.
2. Check the PDF: text layer present, encryption, embedded fonts, columns, tables, images.
3. Choose a route (for example a pdf2docx-style converter, or extract then rebuild with python-docx); confirm the tool is available before using it.
4. Convert into a new file and keep the original PDF untouched.
5. Repair the result: replace text boxes with paragraphs, restore Heading styles, rebuild lists, remove hard line breaks inside paragraphs and hyphenation artifacts.
6. Re-check tables for merged cells, header rows and number alignment; re-insert images with correct size.
7. For Thai, confirm vowel and tone marks are attached correctly and fonts map to installed Thai fonts.
8. List every spot where layout could not be preserved.

## Output
The .docx file plus a loss report: page, element, issue, and suggested manual fix.

## Verify
- Word count and page-by-page text match the PDF within a small tolerance.
- Table cell contents and totals match the source.
- Headings, numbering and images appear in the same order as in the PDF.
