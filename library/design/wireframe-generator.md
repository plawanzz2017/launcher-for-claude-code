---
name: wireframe-generator
group: web-development-ui-ux
description: "Produce low-fidelity wireframes and page structure: content blocks, navigation, annotated flows. Pick it to settle layout and information architecture before visual design or coding."
keywords_th: ["ทำ wireframe", "โครงหน้าเว็บ", "ร่างหน้าจอ", "โครงสร้างเนื้อหา", "แผนผังเว็บไซต์", "เวอร์ชันร่าง UI", "flow หน้าจอ", "low-fidelity"]
keywords_en: ["low-fidelity layout", "sitemap", "page skeleton", "annotated wireframe", "information architecture", "screen flow", "content blocks", "clickable prototype"]
related: ["ui-design", "ux-research", "responsive-layout", "product-mockup"]
---
# wireframe-generator

## When to use
- A new feature needs agreed structure before any visual styling.
- Stakeholders need to compare two layout options for a page.
- Developers need a sitemap and per-page content block list to estimate work.

## When NOT to use
- Polished visuals with brand color and type: use `ui-design`.
- Realistic product images for marketing: use `product-mockup`.

## Procedure
1. List user tasks and required content per page; build a sitemap with page depth and primary navigation (aim for shallow depth, labels in users' words).
2. Draw the flow between pages including entry points, errors and exits.
3. For each page, place blocks in priority order: header, primary action, content, secondary actions, footer; use grayscale and placeholder text only.
4. Create mobile-first versions, then note how blocks reflow at tablet and desktop breakpoints.
5. Annotate each block: purpose, data source, interaction, validation rule, empty/error/loading behavior.
6. Mark every form field with type, required flag, and error message.
7. Output as editable file (HTML/SVG or Mermaid for flows) saved under the project docs folder.
8. Review against the task list: each task reachable in the fewest steps.

## Output
Sitemap, flow diagram, and annotated wireframe per page (mobile and desktop) in an editable local file, plus an open-questions list.

## Verify
- Every user task from step 1 is completable via the drawn flow.
- No page lacks a defined empty, error and loading state note.
- Wireframes contain no final colors or imagery that could bias review.
