---
name: document-merger
group: document-office-automation
description: "Combine several Word or PDF files into one document with consistent page setup, numbering, bookmarks and table of contents. Use when assembling a pack or bundle from parts."
keywords_th: ["รวมไฟล์", "รวม pdf", "รวมเอกสาร", "ต่อไฟล์ word", "ทำเล่มรายงาน", "รวมหลายไฟล์เป็นไฟล์เดียว", "สารบัญอัตโนมัติ"]
keywords_en: ["combine pdf", "merge files", "concatenate documents", "bundle pack", "append pages", "join word files", "assemble report", "bookmarks"]
related: ["document-splitter", "pdf-editor", "document-formatting", "document-indexing"]
---
# document-merger

## When to use
- Monthly report parts from different teams must become one PDF pack.
- A tender submission needs a cover, contract, annexes and certificates in a fixed order.
- Several Word chapters must be joined with continuous numbering and one table of contents.

## When NOT to use
- You need to cut one file into pieces: use `document-splitter`.
- You need to edit the content inside one page: use `pdf-editor`.

## Procedure
1. Get the ordered input list and write it to a manifest with page counts and file hashes.
2. Check each input opens: encrypted or password-protected files, corrupt pages, and missing fonts.
3. Normalize page size and orientation (A4 vs Letter); decide scale-to-fit or keep per section.
4. For PDF use a library such as pypdf PdfWriter or qpdf (confirm which is available); preserve or rebuild bookmarks, one entry per source file.
5. For Word, resolve style conflicts by mapping to one template, restart or continue list numbering deliberately, use section breaks to keep per-part headers.
6. Rebuild page numbers, table of contents and cross-references; check internal links and form field name collisions.
7. Compare output size with the sum of inputs; look for duplicated embedded fonts or images.
8. Write to a new file; never overwrite an input.

## Output
One merged file, the manifest (source, page range in output, hash) and a short list of warnings such as size changes or dropped fields.

## Verify
- Output page count equals the sum of input page counts.
- Bookmarks and TOC entries land on the right pages when clicked.
- Thai text and images render the same as in sources on a sampled page from each part.
