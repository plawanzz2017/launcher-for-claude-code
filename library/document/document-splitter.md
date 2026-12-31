---
name: document-splitter
group: document-office-automation
description: "Split a large PDF or Word file into separate documents by page range, bookmarks, separator pages or keyword markers, with safe file names and a manifest. Use for scan batches."
keywords_th: ["แยกไฟล์", "แยกหน้า pdf", "ตัดเอกสาร", "แบ่งไฟล์", "แยกใบแจ้งหนี้", "แยกตามบุ๊กมาร์ก", "สแกนรวมหลายฉบับ"]
keywords_en: ["split pdf", "extract pages", "page ranges", "burst document", "separator sheet", "batch scan split", "chunk by bookmark", "manifest"]
related: ["document-merger", "pdf-editor", "document-classifier", "document-indexing"]
---
# document-splitter

## When to use
- One scan contains 200 invoices that must become 200 files named by invoice number.
- A long report must be divided per chapter using its bookmarks.
- A file exceeds an upload size limit and must be cut into parts.

## When NOT to use
- You want to join files together: use `document-merger`.
- You need to decide what type each resulting document is: use `document-classifier`.

## Procedure
1. Confirm the split rule: fixed page ranges, bookmark level, blank or barcode separator pages, keyword marker (for example a header phrase on the first page of each document), or maximum size.
2. Read the page count and outline; for scans without text, run OCR first to find markers.
3. Compute boundaries and print them as a table (document no., first page, last page) before cutting; check for gaps and overlaps.
4. Handle edge cases: odd back sides, blank separator pages to drop, documents that span a boundary.
5. Build file names from a field plus a sequence number; strip Windows-illegal characters (< > : " / \ | ? *), keep full path under the 260-character limit, and avoid duplicates.
6. Write pieces with a PDF library such as pypdf or qpdf (confirm availability), remapping bookmarks and links.
7. Write all outputs into a new empty folder; never overwrite or remove the source.
8. Save a manifest CSV.

## Output
A folder of split files plus manifest.csv (output file, source file, source page range, page count, marker used).

## Verify
- Sum of output pages (minus dropped separators, listed) equals the source page count.
- Every source page appears in exactly one output.
- First and last page of a random sample of outputs match the expected marker or content.
