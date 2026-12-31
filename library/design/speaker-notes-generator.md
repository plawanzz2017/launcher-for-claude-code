---
name: speaker-notes-generator
group: presentation-visualization
description: "Writes timed speaker notes and talking points for each slide, with transitions, evidence cues and likely audience questions. Pick it when a deck needs a script or presenter prompts."
keywords_th: ["เขียนสคริปต์พูด", "สคริปต์นำเสนอ", "speaker notes", "บทพูดสไลด์", "โน้ตผู้พูด", "เตรียมพูดพรีเซนต์", "ประเด็นพูดแต่ละสไลด์"]
keywords_en: ["speaker notes", "presentation script", "talking points", "presenter notes", "slide narration", "Q&A prep", "talk timing"]
related: ["executive-presentation", "pitch-deck-builder", "presentation-summarizer", "voiceover-generation"]
---
# speaker-notes-generator

## When to use
- A 15-minute pitch needs per-slide talking points within a time limit.
- A colleague will present your deck and needs notes on context and numbers.
- An executive review requires anticipated questions with prepared answers.

## When NOT to use
- Producing audio narration files: use `voiceover-generation`.
- Building the deck itself: use `slide-generator`.

## Procedure
1. Confirm audience, total time, language and speaking style (script versus bullet prompts); read the deck in order and extract each slide's claim.
2. Allocate time: roughly 1-2 minutes per content slide, budget by section, and reserve 20% for questions; speaking pace about 130 words per minute in English, so a 1-minute slide holds about 130 words.
3. For each slide write: the one-sentence takeaway, the evidence to point at (which number or chart region), and a transition sentence to the next slide.
4. Quote figures exactly as on the slide with units and period; add the source for any number the presenter may be asked about.
5. Add cues in brackets: [pause], [click], [demo], and mark slides that can be skipped if time runs short.
6. Write 5-8 likely questions with short answers and flag topics where the data is not in the deck.
7. Write notes into the PPTX notes field and also export a print handout.

## Output
Per-slide notes (takeaway, evidence cue, transition, time), a skip list, a Q&A sheet, and the updated PPTX notes.

## Verify
- Sum of per-slide times equals the allotted time.
- Every number in notes matches the slide.
- Transitions connect each slide to the next without a logical jump.
