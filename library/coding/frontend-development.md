---
name: frontend-development
group: programming-software-engineering
description: "Builds browser UI with components, state, accessibility (WCAG 2.2 AA), Core Web Vitals and Playwright or Testing Library tests. Pick it for web front-end features and defects."
keywords_th: ["พัฒนา frontend", "หน้าเว็บ", "คอมโพเนนต์", "แก้ ui พัง", "ความเร็วหน้าเว็บ", "responsive", "react vue"]
keywords_en: ["frontend", "ui components", "state management", "core web vitals", "wcag", "playwright", "testing library", "bundle size"]
related: ["react-development", "ui-design", "web-accessibility", "web-performance"]
defers_to: ["engineering-core", "tdd"]
---
# frontend-development

## When to use
- Building a page, form or component with loading, empty and error states.
- Fixing layout, state or rendering bugs in an existing web UI.
- Improving slow pages or accessibility failures found in an audit.

## When NOT to use
- The task is visual or interaction design without code: use `ui-design`.
- The task is server logic or persistence: use `backend-development`.

## Procedure
1. Confirm the framework, version, router, styling approach and browser support list from `package.json` and config files.
2. Reuse existing components and design tokens before creating new ones.
3. Keep server data separate from UI state; define the loading, empty, error and success states for each view.
4. Use semantic HTML, label every control, ensure keyboard operation and visible focus, and meet 4.5:1 text contrast.
5. Never inject unsanitized HTML (`dangerouslySetInnerHTML`, `v-html`, `innerHTML`); keep tokens out of local storage unless the project already mandates it.
6. Check responsive behavior at the project's breakpoints and with long Thai or English strings.
7. Test behavior with Testing Library and critical flows with Playwright; run lint and type checks (`tsc --noEmit`).
8. Measure with Lighthouse or the project's tooling against LCP 2.5 s or less, INP 200 ms or less and CLS 0.1 or less, and inspect bundle size changes.

## Output
Component and style changes, tests, screenshots or a description of each state, and the lint, type and test results with performance numbers.

## Verify
- The flow works by keyboard alone and an automated accessibility scan reports no new violations.
- All four data states render without console errors.
- Bundle size and Web Vitals did not regress against the baseline.
