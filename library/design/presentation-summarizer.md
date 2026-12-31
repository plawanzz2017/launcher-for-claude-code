---
name: presentation-summarizer
group: presentation-visualization
description: "Condenses an existing slide deck into an executive summary, key messages and decisions, keeping figures traceable to slide numbers. Pick it to digest decks, not to rebuild them."
keywords_th: ["สรุปสไลด์", "สรุปพรีเซนเทชัน", "สรุปงานนำเสนอ", "สรุปเด็คผู้บริหาร", "ย่อสไลด์", "สรุปประเด็นสำคัญ", "สรุป PowerPoint"]
keywords_en: ["summarize deck", "slide summary", "executive summary", "pptx digest", "key takeaways", "deck TL;DR", "presentation recap"]
related: ["document-summarizer", "executive-briefing", "presentation-quality-checker", "action-item-extraction"]
---
# presentation-summarizer

## When to use
- A 40-slide quarterly review must be reduced to a one-page brief for an executive.
- Attendees missed a presentation and need the decisions and numbers.
- Several vendor decks must be compared through short, consistent summaries.

## When NOT to use
- Summaries of Word or PDF reports: use `document-summarizer`.
- Rewriting the deck's design or flow: use `slide-editor`.

## Procedure
1. Confirm audience, target length (e.g. 5 bullets or 1 page) and which slides are in scope; extract text, tables, chart data and speaker notes from the PPTX.
2. Map the deck's structure: section titles, the stated problem, evidence slides, conclusion and ask.
3. Capture every quantitative claim as value, unit, period and slide number; read chart values from embedded data, not from eyeballing images.
4. Separate findings, decisions requested, risks and next steps, and record owners and dates where stated.
5. Draft the summary leading with the conclusion, then 3-5 supporting points, each with its slide reference like [s12].
6. Mark content that is inferred, unreadable (image-only) or contradictory between slides instead of smoothing it over.
7. Cut to the length limit by removing background that the audience already knows.

## Output
One-page summary (headline, key points with slide references, decisions and actions) plus a table of extracted figures with slide numbers and a list of gaps or ambiguities.

## Verify
- Each number in the summary matches the cited slide.
- No conclusion appears that the deck does not state.
- Decisions and owners listed equal those in the source slides.
