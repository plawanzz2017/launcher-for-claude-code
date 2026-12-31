---
name: design-system
group: web-development-ui-ux
description: "Build or audit a design system: design tokens, component library, usage rules, versioning. Pick it to make UI consistent across pages and teams with reusable, documented components."
keywords_th: ["ระบบดีไซน์", "design token", "คลังคอมโพเนนต์", "ความสม่ำเสมอของ UI", "สไตล์การ์ด", "คู่มือ UI", "ธีมสี", "ปรับมาตรฐาน UI"]
keywords_en: ["design tokens", "component library", "Storybook", "style guide", "theming", "dark mode tokens", "component API", "visual regression"]
related: ["ui-design", "react-development", "vue-development", "html-css-development"]
---
# design-system

## When to use
- Several pages use inconsistent buttons, colors and spacing and need one source of truth.
- A second product or theme (e.g. dark mode) must reuse the same components.
- Developers ask for documented component props, states and accessibility rules.

## When NOT to use
- Designing one specific screen: use `ui-design`.
- Implementing the components in a framework only: use `react-development` or `vue-development`.

## Procedure
1. Audit existing UI: inventory distinct colors, font sizes, spacings, radii and components; count duplicates.
2. Define tokens in tiers: primitive (blue-600), semantic (color-action), component (button-bg); export as CSS custom properties or JSON (confirm the token format the team uses).
3. Fix scales: spacing 4/8 px base, type ratio, elevation levels, breakpoints.
4. Specify each component: anatomy, variants, states, sizes, keyboard behavior, ARIA pattern, do/don't examples.
5. Check contrast per token pairing in every theme (4.5:1 text, 3:1 UI).
6. Document in a browsable catalog (Storybook or equivalent) with live examples.
7. Set governance: naming convention, semantic versioning, deprecation policy, change log.
8. Replace ad hoc values in one pilot page and measure remaining hard-coded values.

## Output
Token file, component specification set, catalog documentation, versioning policy, and an audit report with a migration list.

## Verify
- No hard-coded color or spacing remains in migrated pilot code.
- Contrast passes for all semantic pairs in every theme.
- Each component documents all states and keyboard behavior.
