---
name: react-development
group: web-development-ui-ux
description: "Build and fix React UIs: components, hooks, state management, data fetching, rendering performance, tests. Pick it for React/TypeScript front-end tasks, not Next.js server features."
keywords_th: ["เขียน React", "คอมโพเนนต์ React", "hooks", "state management", "หน้าเว็บ React", "re-render ช้า", "useEffect", "ฟอร์ม React"]
keywords_en: ["React hooks", "useEffect dependencies", "state lifting", "React Testing Library", "memoization", "context vs store", "controlled inputs", "React Query"]
related: ["nextjs-development", "typescript-developer", "frontend-debugging", "unit-testing"]
defers_to: ["tdd", "engineering-core"]
---
# react-development

## When to use
- A screen design must become reusable React components with typed props.
- A component re-renders too often or an effect loops or shows stale data.
- Form, list or fetched-data state needs a clean structure (local, lifted, context or store).

## When NOT to use
- Routing, SSR or server components: use `nextjs-development`.
- Only a Vue codebase is involved: use `vue-development`.

## Procedure
1. Read the package.json for React version, TypeScript, bundler, test runner and state library; follow existing conventions.
2. Split the UI into components by responsibility; keep state at the lowest common parent and derive values instead of duplicating them.
3. Type props and events (TypeScript); give list items stable `key` values, never array index for reorderable lists.
4. Write effects only for synchronization with external systems; list all dependencies, return cleanup, and cancel stale requests with AbortController.
5. Use a data-fetching layer (e.g. TanStack Query if already used) to handle loading, error, empty and caching states.
6. Build forms as controlled or library-managed with validation messages and accessible labels.
7. Optimize only after measuring with React DevTools Profiler; apply `memo`, `useMemo`, `useCallback` or list virtualization where the profile shows cost.
8. Test behavior with React Testing Library by role and text, not implementation details.

## Output
Component source files, tests, and a short note on state ownership, props contract and any profiler findings.

## Verify
- Tests pass and cover loading, error and empty states.
- No exhaustive-deps lint warnings or console warnings in dev (including StrictMode double-invoke).
- Components are operable by keyboard and expose roles/labels.
