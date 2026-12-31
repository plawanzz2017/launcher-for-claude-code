---
name: nextjs-development
group: web-development-ui-ux
description: "Build or modify Next.js apps: choose router, server vs client components, data fetching, caching, route handlers and build checks. Use for any Next.js page, API route or rendering issue."
keywords_th: ["เน็กซ์เจเอส", "สร้างเว็บ next.js", "app router", "server component", "หน้าเว็บ ssr", "api route", "แก้ next build error"]
keywords_en: ["next.js", "app router", "server components", "ssr ssg isr", "route handler", "next build", "middleware"]
related: ["react-development", "typescript-developer", "frontend-development", "web-performance"]
defers_to: ["engineering-core", "ports"]
---
# nextjs-development

## When to use
- Adding a page, layout, route handler (`route.ts`) or middleware to a Next.js project.
- Deciding between static, dynamic or incrementally revalidated rendering for a page.
- Fixing hydration mismatches, caching surprises or `next build` failures.

## When NOT to use
- Plain React SPA with no Next.js: use `react-development`.
- Pure styling or markup work: use `html-css-development`.

## Procedure
1. Read `package.json` for the exact Next.js version and check whether the project uses `app/` or `pages/`; caching defaults differ between versions, so confirm them in that version's docs.
2. Default to Server Components; add `"use client"` only to the smallest leaf that needs state, effects or browser APIs.
3. Fetch data on the server; set the cache or `revalidate` option explicitly per request instead of relying on defaults.
4. Keep secrets server-side: only variables prefixed `NEXT_PUBLIC_` reach the browser, so grep client files for anything else.
5. Use `next/image` (with width/height or `fill`) and `next/font` to avoid layout shift; whitelist remote image hosts in config.
6. Validate route handler input (schema parse) and return correct status codes.
7. Choose the dev port through `ports`; never use the framework default.
8. Run lint, type-check and `next build`; read the route table to confirm each route is static or dynamic as intended.

## Output
Working Next.js code changes plus a short note listing each route, its rendering mode, cache/revalidate setting and the build result.

## Verify
- `next build` passes with zero type or lint errors and the route table matches the intended rendering modes.
- No server-only secret or module appears in the client bundle or browser network tab.
- A hard refresh shows no hydration warnings in the console.
