---
name: accessibility-testing
group: quality-assurance-testing
description: "Test web or app screens against WCAG 2.2 AA with automated scans, keyboard and screen-reader checks. Pick it to find and document accessibility barriers."
keywords_th: ["ทดสอบการเข้าถึง", "ตรวจ WCAG", "ทดสอบ screen reader", "ทดสอบคีย์บอร์ด", "ตรวจค่าคอนทราสต์", "ผู้พิการทางสายตา", "มาตรฐานการเข้าถึงเว็บ"]
keywords_en: ["WCAG 2.2 AA", "axe-core scan", "screen reader NVDA", "keyboard navigation", "color contrast ratio", "ARIA name role value", "a11y audit"]
related: ["web-accessibility", "ui-testing", "usability-testing", "test-automation"]
defers_to: ["testplan"]
---
# accessibility-testing

## When to use
- Auditing a page or flow against WCAG 2.2 Level AA before release or procurement sign-off.
- Verifying a fix for a reported barrier such as a keyboard trap or unlabeled control.
- Adding automated accessibility checks to an existing UI test suite.

## When NOT to use
- Designing accessible components from scratch: use `web-accessibility`.
- General ease-of-use research with participants: use `usability-testing`.

## Procedure
1. Confirm the conformance target (WCAG version and level), pages or flows in scope, and supported browser and assistive-technology combinations.
2. Run an automated scan (for example axe-core; confirm what the project uses); treat it as partial coverage, since automation catches only a subset of issues.
3. Test keyboard only: Tab order is logical, no traps, focus is visible (2.4.7), all functions are operable, and modal focus is managed.
4. Check contrast: normal text at least 4.5:1, large text and UI components at least 3:1; measure rather than eyeball.
5. Test with a screen reader (for example NVDA with Firefox or Chrome; confirm what is available): each control exposes name, role and value (4.1.2), headings and landmarks are meaningful, errors and dynamic updates are announced.
6. Check forms (labels, error identification and suggestions), images (alt text equivalence), zoom to 200 percent and 400 percent reflow, text spacing and pointer target size.
7. Map each failure to its success criterion number, severity and affected user group.
8. Retest fixes with the same tool and steps.

## Output
An audit table: page, WCAG criterion, result, evidence, severity, recommended fix; plus a summary of conformance by criterion and the methods used.

## Verify
- Every automated violation was manually confirmed or dismissed with reason.
- Each failure cites a specific success criterion.
- Keyboard and screen-reader checks were done on the key flows, not only on the scanner's pages.
