---
name: ui-testing
group: quality-assurance-testing
description: "Plan and execute functional tests of web or app screens: locators, states, viewports, browsers, visual diffs. Pick it to verify what users see and click."
keywords_th: ["ทดสอบ UI", "ทดสอบหน้าจอ", "ทดสอบหน้าเว็บ", "ทดสอบฟอร์ม", "ทดสอบข้ามเบราว์เซอร์", "เปรียบเทียบภาพหน้าจอ", "ทดสอบปุ่ม"]
keywords_en: ["front-end testing", "cross-browser testing", "visual regression", "Playwright Cypress Selenium", "form validation test", "responsive viewport test", "component testing"]
related: ["end-to-end-testing", "test-automation", "usability-testing", "accessibility-testing"]
defers_to: ["testplan"]
---
# ui-testing

## When to use
- Verifying a new form, table or checkout screen: validation messages, disabled states, success and error paths.
- Checking layout and behavior across browsers and viewport widths after a front-end change.
- Detecting unintended visual changes with baseline screenshot comparison.

## When NOT to use
- Backend contract checks without a browser: use `api-testing`.
- Judging whether users understand the design: use `usability-testing`.

## Procedure
1. Identify screens, user roles and acceptance criteria; confirm target browsers, viewports and the environment URL.
2. List UI states per screen: empty, loading, populated, error, permission-denied, long text, and locale/Thai text rendering.
3. Derive cases with equivalence classes and boundary values for each input (length limits, required fields, date formats).
4. Choose locators by role, label or a dedicated test attribute rather than brittle CSS/XPath; confirm which runner the project uses (Playwright, Cypress, Selenium).
5. Seed test data through API or fixtures, not through the UI under test, and keep each case independent.
6. Execute across the browser/viewport matrix; use explicit waits on conditions, never fixed sleeps; capture screenshot and console errors on failure.
7. For visual checks, mask dynamic regions (timestamps, ads) and review baseline diffs by hand before approving them.
8. Record expected vs actual with screenshot evidence and classify defects by severity.

## Output
A UI case list mapped to acceptance criteria, a pass/fail matrix by browser and viewport, and a defect list with screenshots and reproduction steps.

## Verify
- Each acceptance criterion maps to at least one executed case.
- A failing case fails for the stated reason (not a timing or locator issue), confirmed by a rerun.
- Baseline images were approved by a person, not auto-updated.
