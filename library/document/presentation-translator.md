---
name: presentation-translator
group: presentation-visualization
description: "Translates slide decks between Thai and English while preserving layout, numbers, terminology and speaker notes. Pick it when a PPTX must be localized without breaking the design."
keywords_th: ["แปลสไลด์", "แปลพรีเซนเทชัน", "แปลไทยเป็นอังกฤษ", "แปลอังกฤษเป็นไทย", "แปล PowerPoint", "แปลงานนำเสนอ", "แปลสไลด์ผู้บริหาร"]
keywords_en: ["translate slides", "localize deck", "Thai English translation", "pptx translation", "bilingual presentation", "translate speaker notes", "glossary translation"]
related: ["document-translator", "multilingual-communication", "slide-editor", "presentation-quality-checker"]
---
# presentation-translator

## When to use
- An English investor deck must be delivered in Thai for a local board meeting.
- A Thai internal training deck needs an English version for a regional office.
- A bilingual deck needs both languages on the same slides without overflow.

## When NOT to use
- Plain documents and PDFs: use `document-translator`.
- Condensing or restructuring content: use `presentation-summarizer`.

## Procedure
1. Extract all text runs per slide: titles, body, tables, chart titles and labels, SmartArt, alt text, footers and speaker notes.
2. Build a glossary of product names, acronyms and domain terms; keep brand names and code in the original, and confirm preferred terms with the owner.
3. Translate in context of the slide, not run by run; keep numbers, units, dates and currency unchanged, and state the calendar when converting years (CE versus BE).
4. Preserve the tone: formal register for executives; consistent Thai particles and no mixed romanisation.
5. Write text back into the same runs to retain formatting; set the correct language tag and a font with Thai glyphs (check line height, since Thai stacks vowels and tone marks).
6. Check expansion: Thai has no spaces between words, so inspect wraps and overflow; shrink text only to a readable minimum, or edit wording first.
7. Translate chart axis labels and legends in the embedded chart data.

## Output
Translated PPTX, the glossary, and a change log listing slides with shortened text or open terminology questions.

## Verify
- Every number, date and name matches the source slide.
- No untranslated leftover strings in notes, charts or footers.
- No text overflow or clipped glyphs when rendered.
