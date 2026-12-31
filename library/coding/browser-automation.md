---
name: browser-automation
group: web-development-ui-ux
description: "Script real browsers to drive web UIs for end-to-end checks, form filling or data capture on sites you are allowed to automate. Pick it for stable, repeatable browser scripts."
keywords_th: ["สคริปต์ควบคุมเบราว์เซอร์", "ทดสอบเว็บอัตโนมัติ", "กรอกฟอร์มอัตโนมัติ", "ดึงข้อมูลจากหน้าเว็บ", "จับภาพหน้าจออัตโนมัติ", "เทสต์ login อัตโนมัติ", "headless browser"]
keywords_en: ["Playwright", "Puppeteer", "Selenium", "headless Chrome", "web scraping", "selector locator", "auto-wait", "page screenshot"]
related: ["end-to-end-testing", "ui-testing", "test-automation", "rpa-automation"]
---
# browser-automation

## When to use
- Automating a multi-step web flow (login, search, submit, download) that has no usable API.
- Building browser-level regression checks for a checkout or signup journey.
- Capturing screenshots or rendered DOM from your own or explicitly permitted pages.

## When NOT to use
- Writing the wider test suite strategy and assertions: use `end-to-end-testing`.
- Automating desktop or back-office apps beyond the browser: use `rpa-automation`.

## Procedure
1. Confirm authorization: you own the target or hold written permission; read the site's terms and robots.txt; check for an official API first. Stop if none of these hold.
2. Pick the driver (Playwright, Puppeteer or Selenium) based on what the project already uses; confirm the version and browser binaries before writing code.
3. Choose locators in this order: role or label, test id (data-testid), then stable CSS. Avoid positional XPath and generated class names.
4. Rely on the driver's auto-waiting and explicit condition waits (element visible, network idle, response matched). Never use fixed sleeps.
5. Keep credentials out of scripts: read them from environment variables or a secret store, use a dedicated test account, and never log them.
6. Isolate state: a fresh browser context per run, controlled cookies and storage, deterministic test data.
7. Throttle requests, cap concurrency and respect rate limits so the target is not stressed.
8. Capture traces, screenshots and console and network logs on failure, and run headless in CI.

## Output
- Script or test files with a locator map.
- A run command and configuration file.
- Failure artifacts (trace, screenshot, log) and a short note on scope and authorization.

## Verify
- Run the script 5 times in a row; it passes every time with no sleeps, or flakiness is reported with the rate.
- Break one locator on purpose; the failure message names the step and attaches a screenshot.
- Grep the repo and logs for passwords, tokens and cookies; none appear.
