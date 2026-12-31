---
name: typescript-developer
group: programming-software-engineering
description: "Writes and fixes TypeScript with strict typing, runtime validation at boundaries, and tests. Pick it for typed Node, frontend or library code, or migrating JavaScript to TypeScript."
keywords_th: ["เขียน typescript", "แก้ type error", "ย้าย js เป็น ts", "ตั้งค่า tsconfig", "กำหนด type ให้ API", "เขียนเทสต์ vitest", "generic type"]
keywords_en: ["tsconfig strict", "type narrowing", "zod validation", "discriminated union", "vitest jest", "ESLint typescript", "generics", "declaration files"]
related: ["javascript-developer", "react-development", "nextjs-development", "frontend-development"]
defers_to: ["engineering-core", "tdd"]
---
# typescript-developer

## When to use
- A TypeScript module, API handler or library needs to be written or extended.
- Compiler errors or `any` leakage must be resolved properly rather than silenced.
- A JavaScript file or package is being migrated to TypeScript.

## When NOT to use
- Plain JavaScript work with no typing change: use `javascript-developer`.
- Component and UI design questions: use `react-development`.

## Procedure
1. Read `package.json`, `tsconfig.json`, the lint config and the test runner config to learn the module system (ESM or CommonJS), target and strictness flags.
2. Prefer `strict: true`; when migrating, enable flags incrementally (`noImplicitAny`, `strictNullChecks`) and record the order.
3. Write the failing test first with the project's runner (for example Vitest or Jest).
4. Model data with precise types: discriminated unions with exhaustive `switch` and a `never` check, `unknown` over `any`, `readonly` where mutation is not needed, type guards for narrowing.
5. Types vanish at runtime, so validate external input (HTTP bodies, files, environment) with a schema library such as zod and infer the type from the schema.
6. Avoid `as` casts and `@ts-ignore`; if unavoidable, add a comment with the reason. Handle `Promise` rejections and never leave floating promises.
7. Run the type check (`tsc --noEmit`), the linter and the tests using the repo's scripts.
8. Keep public exported types stable and note any breaking change.

## Output
A diff with typed code and tests, plus the commands run and their outcomes, and a list of any remaining casts with reasons.

## Verify
- `tsc --noEmit` reports no errors without added `ts-ignore` lines.
- External inputs are validated at runtime, not only typed.
- Tests cover at least one invalid-input path.
