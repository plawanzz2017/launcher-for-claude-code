---
name: responsive-layout
group: web-development-ui-ux
description: "Implement layouts that adapt across phones, tablets and desktops using CSS Grid, Flexbox, container and media queries. Pick it to fix broken mobile views or build fluid page structure."
keywords_th: ["เว็บรองรับมือถือ", "responsive", "จอมือถือเพี้ยน", "breakpoint", "จัดเลย์เอาต์", "ปรับขนาดตามหน้าจอ", "grid flexbox", "ตารางล้นจอ"]
keywords_en: ["media queries", "container queries", "CSS grid", "flexbox", "mobile-first", "fluid typography clamp", "viewport meta", "horizontal overflow"]
related: ["html-css-development", "ui-design", "web-accessibility", "frontend-debugging"]
---
# responsive-layout

## When to use
- A page scrolls horizontally or overlaps on a 360 px phone.
- A desktop-only layout must become mobile-first with tablet and desktop variants.
- A card grid or data table needs to reflow without fixed widths.

## When NOT to use
- General semantic markup and styling work: use `html-css-development`.
- Diagnosing a non-layout script error: use `frontend-debugging`.

## Procedure
1. Confirm target viewports (e.g. 360, 768, 1280, 1920 px) and supported browsers; check the viewport meta tag `width=device-width, initial-scale=1`.
2. Write base styles for the narrowest width first, then add `min-width` media queries only where content breaks, not at device names.
3. Use Grid for two-dimensional areas (`repeat(auto-fit, minmax(16rem, 1fr))`) and Flexbox for one-dimensional rows; avoid fixed pixel widths.
4. Use relative units (rem, %, `clamp()` for fluid type and spacing); add `max-width` and `min-width: 0` on flex/grid children to stop overflow.
5. Make images and media fluid with `max-width: 100%`, `height: auto`, `srcset`/`sizes`, and aspect-ratio to prevent layout shift.
6. Use container queries for components reused in different-width slots.
7. Handle tables by wrapping in a scroll container or restacking rows.
8. Test at 200% zoom and 320 px width (WCAG reflow), plus orientation changes.

## Output
CSS/HTML changes with documented breakpoints, plus a viewport test matrix with screenshots.

## Verify
- No horizontal scrollbar at 320 px width except intentional table scroll.
- Cumulative Layout Shift stays low after images load.
- Touch targets and text remain usable at 200% zoom.
