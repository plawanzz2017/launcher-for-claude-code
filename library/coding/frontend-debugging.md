---
name: frontend-debugging
group: web-development-ui-ux
description: "Find root causes of broken UI behavior using DevTools, console, network, source maps and framework tools. Pick it when a page renders wrongly, hangs, leaks memory or errors in the browser."
keywords_th: ["แก้บั๊กหน้าเว็บ", "หน้าจอแสดงผลผิด", "console error", "ดีบั๊ก JavaScript", "หน้าเว็บช้าหรือค้าง", "state ไม่อัปเดต", "layout เพี้ยน", "แก้ error React"]
keywords_en: ["DevTools", "source map", "hydration mismatch", "memory leak", "stale closure", "layout shift", "breakpoint", "React DevTools"]
related: ["debugging", "web-performance", "react-development", "ui-testing"]
defers_to: ["diagnose"]
---
# frontend-debugging

## When to use
- A component renders wrong data, flickers, or does not update after a state change.
- The console shows runtime errors, a failed hydration, or a request that fails only in one browser.
- A page freezes, scrolls janky, or memory climbs after repeated navigation.

## When NOT to use
- Backend or server-side faults with no browser symptom: use `debugging`.
- Slow load that needs systematic budgeting and tuning: use `web-performance`.

## Procedure
1. Reproduce first. Record exact URL, browser and version, viewport, account role, data state and steps; reduce to the smallest repro. If it cannot be reproduced, say so.
2. Read the console and Network panel: failing status, blocked CORS, wrong payload, and response headers. Enable source maps so stack traces point to original files.
3. Bisect: toggle extensions, disable cache, try a private window, then use git bisect between a good and bad commit when the regression is recent.
4. Inspect state at the failing moment with breakpoints, blackboxed vendor code and the framework devtools (component props, state, render reasons).
5. Check common causes: stale closures, missing effect dependencies, mutated state, key misuse in lists, server and client markup mismatch, race between out-of-order responses.
6. For CSS faults, inspect computed styles, box model and stacking context; for layout shift, check Performance panel layout-shift entries.
7. For leaks, take heap snapshots before and after repeating the action and compare retained objects and detached DOM nodes.
8. Fix the cause, then add a regression test or a documented manual check.

## Output
- Root-cause statement with evidence (screenshot, trace or log line).
- Minimal fix diff and a regression test.
- List of browsers and viewports checked.

## Verify
- The original repro steps no longer fail in each affected browser.
- The console shows no new warnings or errors after the fix.
- The regression test fails when the fix is reverted.
