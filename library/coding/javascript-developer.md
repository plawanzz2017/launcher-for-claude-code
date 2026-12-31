---
name: javascript-developer
group: programming-software-engineering
description: "Writes and fixes JavaScript for Node.js and browsers, covering async flow, modules, DOM behavior and tests. Pick it for JS scripts, web page logic or Node services without type migration."
keywords_th: ["เขียน javascript", "แก้บั๊ก js", "async await ผิดพลาด", "สคริปต์ node", "จัดการ DOM", "เขียน npm package", "แก้ promise ค้าง"]
keywords_en: ["Node.js", "async await promise", "ES modules", "event loop", "DOM events", "npm scripts", "fetch API", "ESLint"]
related: ["typescript-developer", "frontend-development", "html-css-development", "backend-development"]
defers_to: ["engineering-core", "tdd"]
---
# javascript-developer

## When to use
- A Node.js script, Express-style handler or browser script must be written or changed.
- Asynchronous bugs appear: unhandled rejections, race conditions, callbacks firing twice.
- A package needs ES module or CommonJS interoperability fixed.

## When NOT to use
- Typed code or JS to TS migration: use `typescript-developer`.
- Framework component design: use `react-development` or `vue-development`.

## Procedure
1. Read `package.json` (`type`, `engines`, scripts, dependencies) and any lint and test config to know the runtime version and module system.
2. Reproduce the issue or write a failing test with the project's runner (for example `node --test`, Jest or Vitest).
3. Trace async flow explicitly: every promise is awaited or returned, parallel work uses `Promise.all` or `Promise.allSettled`, and sequential dependencies are not accidentally parallel.
4. Check classic traps: `==` coercion, `this` binding in callbacks, closures in loops with `var`, mutation of shared objects, floating-point money math (use integer minor units), and `JSON.parse` on unvalidated input.
5. In browsers, avoid `innerHTML` with untrusted data (use `textContent`), remove listeners you add, and debounce high-frequency events.
6. In Node, never build shell commands or SQL by string concatenation; read secrets from environment variables, not source.
7. Run the linter and tests via the repo's scripts and, for dependency changes, run `npm audit` and review the lockfile diff.
8. Keep the change small and note behavior differences.

## Output
A diff with tests, the commands run with results, and a short note of any async or security risks found.

## Verify
- The regression test fails before and passes after the fix.
- No unhandled promise rejection appears when the tests run.
- The diff contains no user input flowing into `innerHTML`, shell strings or SQL strings.
