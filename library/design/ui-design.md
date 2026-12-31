---
name: ui-design
group: web-development-ui-ux
description: "Design web screens and interface visuals: layout hierarchy, spacing scale, typography, color contrast, component states. Pick it for turning a brief into a screen spec or high-fidelity mock."
keywords_th: ["ออกแบบหน้าจอ", "ออกแบบ UI", "ดีไซน์หน้าเว็บ", "หน้าตาเว็บ", "ปรับ UI ให้สวย", "ออกแบบปุ่ม", "สีและฟอนต์", "ต้นแบบหน้าจอ"]
keywords_en: ["visual hierarchy", "high-fidelity mockup", "screen design", "typography scale", "color contrast", "component states", "spacing grid", "Figma handoff"]
related: ["wireframe-generator", "design-system", "ux-research", "responsive-layout"]
---
# ui-design

## When to use
- A brief describes a new page (e.g. checkout, dashboard shell) and needs a designed screen with states.
- An existing screen looks cluttered and needs hierarchy, spacing and contrast fixes.
- A developer needs a handoff spec: sizes, colors, states, empty/error/loading variants.

## When NOT to use
- Low-fidelity structure only: use `wireframe-generator`.
- Shared tokens and component library governance: use `design-system`.

## Procedure
1. Confirm audience, device targets, brand constraints and the primary task per screen; list the screens and the user flow between them.
2. Define the grid (e.g. 12-column desktop, 4-column mobile) and a spacing scale on a 4/8 px base.
3. Set a type scale (e.g. 1.250 ratio), body ≥16 px, line-height 1.4–1.6.
4. Pick palette roles (primary, surface, text, feedback) and check contrast: text ≥4.5:1, large text and UI boundaries ≥3:1 (WCAG 2.2 AA).
5. Design each component with all states: default, hover, focus-visible, active, disabled, error, loading, empty.
6. Size touch targets ≥24x24 CSS px minimum (WCAG 2.2 SC 2.5.8), preferably 44 px on mobile.
7. Check content stress cases: long Thai strings, 200% zoom, missing images.
8. Write acceptance criteria per screen.

## Output
Per-screen design spec: layout with grid and spacing values, color/type tokens used, component state table, flow notes, and acceptance criteria list.

## Verify
- Every text/background pair has a measured contrast ratio meeting AA.
- Every interactive element has a defined focus and error state.
- Layout survives longest realistic Thai text and 200% zoom without overlap.
