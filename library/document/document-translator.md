---
name: document-translator
group: document-office-automation
description: "Translate Word, PDF or slide text between Thai and English while keeping layout, terminology, numbers and names intact. Use for contracts, manuals and official letters."
keywords_th: ["แปลเอกสาร", "แปลไทยเป็นอังกฤษ", "แปลอังกฤษเป็นไทย", "แปลสัญญา", "แปลคู่มือ", "คลังคำศัพท์", "แปลหนังสือราชการ"]
keywords_en: ["translate document", "thai english translation", "localization", "glossary", "terminology consistency", "bilingual document", "preserve formatting", "back-translation"]
related: ["multilingual-communication", "presentation-translator", "tone-adjustment", "document-formatting"]
---
# document-translator

## When to use
- A Thai contract or SOP needs an English version with the same clause numbering.
- An English technical manual must be delivered in Thai with units and part numbers unchanged.
- A formal letter needs the correct register in the target language.

## When NOT to use
- The file is slides only: use `presentation-translator`.
- You are writing a short chat or email reply across languages: use `multilingual-communication`.

## Procedure
1. Confirm source and target language, audience and register (official/formal, technical, marketing) and whether the translation is certified (a certified one needs a qualified human translator).
2. Build a glossary with the user: preferred terms, do-not-translate items (company names, product codes, part numbers, statute names), and existing translations to reuse.
3. Extract text into segments by paragraph, table cell and footnote, keeping run-level formatting, fields and tracked changes; OCR first if scanned.
4. Translate with surrounding context; keep numbers, units, currencies and clause references unchanged.
5. Apply Thai-specific rules: Buddhist Era vs CE years stated explicitly, Thai vs Arabic numerals per house style, no spaces between Thai words, correct royal/official vocabulary.
6. Reinsert text and check for expansion (English is often longer than Thai in tables and text boxes); adjust fonts or wrapping.
7. Run a terminology consistency check against the glossary.

## Output
A translated file in the original format, an updated glossary, and a list of unresolved terms or ambiguous passages for the user.

## Verify
- Every number, date, amount and proper name matches the source (automated extraction compare).
- Segment count and clause numbering equal the source.
- Back-translate a sample of key clauses and check the meaning has not shifted.
