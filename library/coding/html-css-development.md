---
name: html-css-development
group: web-development-ui-ux
description: "Write and fix semantic HTML5 and modern CSS: landmarks, forms, BEM or utility classes, custom properties, cross-browser quirks. Pick it for static pages or markup/style problems without a framework."
keywords_th: ["เขียน HTML CSS", "โค้ดหน้าเว็บ", "semantic HTML", "แก้ CSS", "ฟอร์มเว็บ", "จัดสไตล์", "ทำเว็บสถิต", "CSS ไม่ทำงาน"]
keywords_en: ["semantic markup", "CSS custom properties", "BEM naming", "specificity", "form markup", "cross-browser CSS", "landing page", "HTML validation"]
related: ["responsive-layout", "frontend-development", "web-accessibility", "design-system"]
---
# html-css-development

## When to use
- A static landing page or email-style page must be built from a design.
- A CSS rule is not applying because of specificity or cascade order.
- A form needs correct labels, input types, validation attributes and error markup.

## When NOT to use
- Component state and routing in a framework: use `react-development` or `vue-development`.
- Breakpoint and reflow problems as the main issue: use `responsive-layout`.

## Procedure
1. Read the design and list content types; map to semantic elements (`header`, `nav`, `main`, `section`, `article`, `footer`, one `h1`, ordered headings).
2. Write HTML first without styling; use `button` for actions and `a` for navigation, never clickable `div`.
3. Build forms with `label for`, correct `type`, `autocomplete`, `required`, `inputmode`, and error text linked by `aria-describedby`.
4. Declare tokens as CSS custom properties on `:root`; apply a naming scheme (BEM or utility) consistently.
5. Keep specificity low: avoid `!important` and ID selectors; order styles reset, base, layout, components, utilities (or use `@layer`).
6. Add `:focus-visible` styles, `prefers-reduced-motion` handling, and `loading="lazy"` plus width/height on images.
7. Validate markup with the W3C validator and lint CSS (e.g. stylelint if the project uses it).
8. Check in the target browsers listed in the brief.

## Output
HTML and CSS files with a short note on structure, naming scheme, browser support and known limitations.

## Verify
- W3C validation returns no errors; heading order is sequential.
- All controls are reachable and operable by keyboard with a visible focus.
- No `!important` or inline style exists unless justified in a comment.
