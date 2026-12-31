---
name: web-accessibility
group: web-development-ui-ux
description: "Make web pages meet WCAG 2.2 AA: semantics, keyboard use, focus, contrast, labels and ARIA. Use when building or auditing UI for screen readers, keyboard and low-vision users."
keywords_th: ["การเข้าถึงเว็บ", "ผู้พิการ", "screen reader", "ค่าคอนทราสต์", "ใช้คีย์บอร์ด", "wcag", "alt text"]
keywords_en: ["wcag 2.2", "a11y", "aria", "keyboard navigation", "color contrast", "screen reader", "focus management"]
related: ["accessibility-testing", "ui-design", "html-css-development", "usability-testing"]
---
# web-accessibility

## When to use
- Building a form, modal, menu or table that must work with keyboard and screen readers.
- Auditing an existing page against WCAG 2.2 level AA before launch.
- Fixing reports such as missing labels, low contrast or focus lost after a dialog closes.

## When NOT to use
- Running a formal test campaign with assistive-tech participants: use `accessibility-testing`.
- Visual redesign without a conformance goal: use `ui-design`.

## Procedure
1. Fix the target: WCAG 2.2 AA unless the client specifies otherwise, and list the pages or flows in scope.
2. Prefer native elements (`button`, `a`, `label`, `table`, landmarks, one `h1`, ordered headings) before any ARIA; first rule of ARIA is not to use it when native works.
3. Check every input has a programmatic label, errors are linked with `aria-describedby`, and images have meaningful or empty `alt`.
4. Contrast: text 4.5:1 (large text 3:1), UI components and focus indicators 3:1; measure real colors, not guesses.
5. Tab through the whole flow: logical order, visible focus, no traps, focus not hidden behind sticky bars (2.4.11), pointer targets at least 24x24 CSS px (2.5.8).
6. For dialogs and menus, move focus in, trap it, close on Escape and return focus to the trigger.
7. Respect `prefers-reduced-motion` and support 200% zoom and 320px reflow without horizontal scroll.
8. Run an automated scan (axe-core or Lighthouse), then a manual pass with a screen reader; automation catches only part of the issues.

## Output
Fixed code plus an issue table: WCAG criterion, location, severity, fix, status.

## Verify
- Axe or Lighthouse reports no violations and the keyboard-only walkthrough completes every task.
- Screen reader announces name, role and state for each control in the flow.
- Contrast values were measured and recorded for all text and focus styles.
