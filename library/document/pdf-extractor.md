---
name: pdf-extractor
group: document-office-automation
description: "Extracts text, tables and metadata from selected PDF pages, keeping page numbers and source references. Pick it for text-based PDFs; scanned ones need OCR first."
keywords_th: ["ดึงข้อความจาก PDF", "ดึงตาราง PDF", "แยกข้อมูล PDF", "อ่านไฟล์ PDF", "แปลง PDF เป็น Excel", "เมทาดาทา PDF", "สกัดข้อมูลใบแจ้งหนี้"]
keywords_en: ["extract text from PDF", "PDF tables", "parse PDF", "pdfplumber", "PDF metadata", "scrape invoice PDF", "text layer"]
related: ["ocr-document", "data-extraction", "pdf-to-word", "document-summarizer"]
---
# pdf-extractor

## When to use
- Tables from a PDF report or invoice must become rows in CSV or a spreadsheet.
- Text from specific pages is needed with page numbers for citation or summarizing.
- Author, creation date, page count and bookmarks must be read from a PDF.

## When NOT to use
- The PDF is a scan with no text layer: use `ocr-document`.
- The goal is an editable Word file: use `pdf-to-word`.

## Procedure
1. Ask which pages to read and how many are expected; do not ingest an entire large file by default.
2. Check for a text layer: extract page 1 and see whether text appears. If empty, stop and route to OCR.
3. Read metadata and page sizes; note encryption and stop if a password is needed.
4. Extract text per page with a tool such as pdfplumber, PyMuPDF or pdftotext (confirm which is available), keeping reading order for multi-column pages.
5. For tables, detect by ruling lines or text alignment, then check column counts are constant and merged cells are handled.
6. For Thai text, inspect output for broken vowel and tone mark ordering or missing spaces, and flag affected pages.
7. Tag every record with source file and page number; keep numbers as raw strings until validated.

## Output
Per-page text and tables (Markdown, CSV or JSON) with file and page references, plus a list of pages with extraction problems.

## Verify
- Row counts and column totals match the figures printed in the PDF.
- Spot-check three random pages against the rendered page.
- No page in the requested range is missing, and Thai strings look correct.
