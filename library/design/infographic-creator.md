---
name: infographic-creator
group: presentation-visualization
description: "Designs a one-page infographic that turns key figures and a short story into a structured visual with icons and sources. Pick it for explainer or summary graphics, not single charts."
keywords_th: ["ทำอินโฟกราฟิก", "อินโฟกราฟิก", "ภาพสรุปข้อมูล", "สื่อภาพสรุป", "ออกแบบภาพข้อมูล", "ภาพอธิบายขั้นตอน"]
keywords_en: ["infographic", "visual summary", "one-pager graphic", "data poster", "explainer graphic", "icon layout", "key figures visual"]
related: ["chart-generator", "poster-design", "data-storytelling", "slide-design"]
---
# infographic-creator

## When to use
- A survey result with 5 headline numbers must become a shareable one-page graphic.
- A 6-step process needs an illustrated explainer for non-technical staff.
- An annual report needs a visual summary of key facts and comparisons.

## When NOT to use
- One standalone data chart: use `chart-generator`.
- Print-size event or campaign posters: use `poster-design`.

## Procedure
1. Define audience, channel (A4, 1080x1350 social, slide) and the single takeaway.
2. Collect facts with source and date; keep 3-7 key figures and drop the rest.
3. Choose a structure: vertical scroll, process flow, comparison, or hierarchy of one hero number plus supporting stats.
4. Sketch a grid first (12-column or 3-block), set reading order top-left to bottom-right, and size elements by importance.
5. Encode numbers honestly: icon arrays and bar lengths proportional to value, area scaled by value not radius, no truncated bars.
6. Set type scale (title, hero number, label, footnote), a palette of 3-4 colours with contrast ratio of at least 4.5:1, and alt text for each graphic block.
7. Build as SVG or slide shapes so text stays editable; export PNG and PDF.
8. Add a source footer with dates and licences for icons and images.

## Output
Editable source file (SVG or PPTX), exported PNG and PDF, and a source log listing each figure with origin and date.

## Verify
- Every number on the graphic matches the source log.
- Proportions of icons and bars match their values.
- Text stays legible at the smallest intended display size.
