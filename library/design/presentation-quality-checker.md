---
name: presentation-quality-checker
group: presentation-visualization
description: "Audits a finished slide deck for message clarity, chart integrity, legibility and source traceability before it is shown. Pick it to review a deck, not to build one."
keywords_th: ["ตรวจสไลด์", "ตรวจคุณภาพงานนำเสนอ", "รีวิวพรีเซนเทชัน", "ตรวจกราฟในสไลด์", "ฟอนต์เล็กเกินไป", "สไลด์อ่านยาก", "ตรวจตัวเลขในสไลด์"]
keywords_en: ["slide deck audit", "presentation review", "chart integrity check", "slide legibility", "action title check", "deck QA", "contrast ratio"]
related: ["slide-design", "executive-presentation", "slide-editor", "data-visualization"]
---
# presentation-quality-checker

## When to use
- A deck is finished and needs a QA pass before a board, customer or conference audience sees it.
- A slide shows a chart or number and someone must confirm it matches the source workbook.
- A deck was edited by several people and fonts, titles and formats have drifted.

## When NOT to use
- Building or restyling slides from scratch: use `slide-generator` or `slide-design`.
- Designing a new chart or dashboard: use `data-visualization`.

## Procedure
1. Record the audience, the one decision or takeaway the deck must drive, and the allowed running time.
2. Read only slide titles in order. Each should be a full-sentence claim (action title); the sequence should read as the argument. Flag topic-label titles.
3. Check one message per slide and count on-slide text; flag dense slides that cannot be read within seconds.
4. Check legibility: body text at least about 18 pt, title larger, contrast ratio at least 4.5:1 (WCAG AA), no information carried by color alone.
5. For every chart verify: axis starts at zero for bars, no truncated or dual axes without labels, units and period stated, legend not needed when direct labels work, and the chart type fits the comparison.
6. Trace each number to its source file, sheet and cell or query. Recompute totals, percentages and deltas; confirm rounding is consistent across slides.
7. Check consistency: same term, number format, date format and template across slides; speaker notes exist where required.
8. Classify findings as blocker, should-fix or nit, each with slide number and a concrete fix.

## Output
A findings table (slide number, issue, severity, suggested fix, source reference) plus a source-trace log and a pass/fail verdict for the deck.

## Verify
- Every number flagged or cleared has a recorded source location and a recomputed value.
- Findings cite slide numbers that exist in the deck.
- Reading only the titles still conveys the deck's argument after fixes.
