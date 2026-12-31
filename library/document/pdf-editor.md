---
name: pdf-editor
group: document-office-automation
description: "Modifies existing PDFs: merge, split, rotate, reorder pages, stamp, annotate, fill forms, set metadata. Pick it when the PDF already exists and its pages or fields must change."
keywords_th: ["แก้ไข PDF", "รวมไฟล์ PDF", "แยกหน้า PDF", "หมุนหน้า PDF", "ใส่ลายน้ำ", "เติมฟอร์ม PDF", "ลบหน้า PDF", "ประทับตรา"]
keywords_en: ["merge PDF", "split PDF", "rotate pages", "watermark PDF", "fill PDF form", "reorder pages", "annotate PDF"]
related: ["pdf-creator", "pdf-extractor", "document-splitter", "document-merger"]
---
# pdf-editor

## When to use
- Several PDFs must be combined, or a page range extracted into a separate file.
- Pages need rotating, reordering, cropping, stamping with a watermark or page numbers.
- An AcroForm must be filled, or metadata and bookmarks corrected.

## When NOT to use
- The text or tables must be pulled out as data: use `pdf-extractor`.
- A PDF must be created from scratch: use `pdf-creator`.

## Procedure
1. Ask which pages or ranges are in scope and whether the original must stay untouched; always write to a new file.
2. Inspect first: page count, page sizes and rotation, encryption, form fields, signatures, bookmarks.
3. Stop and report if the file is password-protected or digitally signed: editing invalidates signatures, and removing a password needs the user's explicit authorization.
4. Apply the operation with a library such as pypdf or qpdf (confirm availability first); use 1-based page numbers in the plan but 0-based in code.
5. For form filling, list field names and types, fill them, and decide whether to flatten.
6. For stamps, check placement against each page's MediaBox/CropBox and rotation.
7. Rebuild bookmarks and update metadata.

## Output
The edited PDF path plus a log: operation, page ranges, input and output page counts, and anything skipped.

## Verify
- Output page count equals the expected arithmetic (inputs minus removed plus added).
- Spot-check first, last and one changed page visually or by text extraction.
- Fonts, links and bookmarks still work and file size is plausible.
