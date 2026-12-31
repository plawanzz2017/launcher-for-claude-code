---
name: ocr-document
group: document-office-automation
description: "Convert scanned PDFs and photos of Thai/English documents into searchable text with confidence scores and checksum validation. Pick it when the source has no text layer."
keywords_th: ["ocr", "สแกนเอกสาร", "แปลงภาพเป็นข้อความ", "อ่านข้อความจากรูป", "pdf สแกน", "ใบกำกับภาษีสแกน", "ocr ภาษาไทย"]
keywords_en: ["text recognition", "scanned pdf", "image to text", "searchable pdf", "handwriting capture", "tesseract", "invoice scan", "deskew"]
related: ["pdf-extractor", "data-extraction", "image-understanding", "document-quality-checker"]
---
# ocr-document

## When to use
- A scanned Thai/English invoice or tax invoice PDF has no text layer and its fields must be extracted.
- A phone photo of a form needs to become editable text or a table.
- A batch of scanned contracts needs a searchable text layer for indexing.

## When NOT to use
- The PDF already has a selectable text layer: use `pdf-extractor`.
- You only need to describe or interpret a picture, not transcribe it: use `image-understanding`.

## Procedure
1. Ask which pages or images to read and the language set (Thai, English or both) before ingesting; attachments cost tokens by size.
2. Test for an existing text layer per page (for example PyMuPDF get_text length); skip OCR on pages that already have one.
3. Preprocess: render at 300 DPI or higher (Thai tone marks and vowels above/below the line need it), deskew, denoise, binarize (Otsu).
4. Confirm which OCR engine and Thai language data are actually available, then run it with a page segmentation mode that fits the layout (single block, multi-column, sparse text).
5. Keep per-word confidence; flag words below about 80 for human review.
6. Validate structured fields: Thai national/tax ID has 13 digits with mod-11 check digit (sum of d1..d12 weighted 13..2, then (11 - sum mod 11) mod 10 = d13); Buddhist Era year = CE + 543; total = sum of lines + 7% VAT.
7. Do not insert or strip spaces in Thai text (no word spaces); watch confusions 0/O, 1/l, and Thai/Arabic digits.
8. Export text plus a review list.

## Output
Searchable PDF or UTF-8 text per page, a JSON/CSV of extracted fields with confidence, and a review list of low-confidence words and failed checksums, with page numbers.

## Verify
- Spot-check at least 5% of pages (and every flagged word) against the source image.
- Check digits, totals and dates reconcile; any mismatch is listed, not silently fixed.
- Output page count equals input page count and the file opens with Thai rendering correctly.
