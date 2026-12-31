---
name: slide-editor
group: presentation-visualization
description: "Edit an existing PowerPoint deck: revise text, swap data, fix layouts and keep the template intact. Use when updating or cleaning a deck someone already built."
keywords_th: ["แก้ไขสไลด์", "อัปเดตตัวเลขในพรีเซนเทชัน", "แก้ powerpoint เดิม", "ปรับเลย์เอาต์สไลด์", "รวมสไลด์หลายไฟล์", "จัดฟอร์แมตสไลด์"]
keywords_en: ["edit pptx", "update deck numbers", "fix slide layout", "merge decks", "replace chart data", "template cleanup"]
related: ["slide-design", "presentation-quality-checker", "presentation-translator", "slide-generator"]
---
# slide-editor

## When to use
- Figures in last quarter's deck must be refreshed with new data and the charts updated.
- Slides from several authors need consistent fonts, layouts and titles.
- Specific slides need rewording, reordering, or removal of outdated content.

## When NOT to use
- A deck must be created from nothing: use `slide-generator`.
- The request is a full visual redesign or new template: use `slide-design`.

## Procedure
1. Work on a copy; record the original file name and slide count. Do not overwrite the source file.
2. Inventory the deck: slide layouts used, placeholders, fonts, embedded vs linked charts, hidden slides, comments, speaker notes.
3. List the exact changes requested, slide by slide, and confirm ambiguous ones.
4. Edit inside layout placeholders rather than adding loose text boxes; keep master fonts and theme colors instead of manual overrides.
5. For charts, update the underlying data sheet, not a pasted image; re-check axis ranges, units and labels.
6. When changing a number, search the whole deck, including notes and appendix, for the same figure and update every occurrence.
7. Render the changed slides to images and inspect for overflow, overlap and broken alignment.
8. Write a change log.

## Output
The edited .pptx under a new file name, plus a change log listing slide number, before, after and reason.

## Verify
- Untouched slides are identical to the original in text and layout.
- Every updated figure is consistent across slides, charts, notes and appendix.
- No text overflow, orphaned placeholders, or leftover old data in chart sheets.
