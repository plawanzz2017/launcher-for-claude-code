---
name: vue-development
group: web-development-ui-ux
description: "Build and fix Vue 3 UIs: Composition API, single-file components, Pinia state, router, reactivity pitfalls, tests. Pick it for Vue front-end work, not Nuxt server concerns."
keywords_th: ["เขียน Vue", "คอมโพเนนต์ Vue", "Pinia", "Vue Router", "reactive ไม่อัปเดต", "Composition API", "ฟอร์ม Vue", "หน้าเว็บ Vue"]
keywords_en: ["Vue 3 composition API", "script setup", "Pinia store", "computed vs watch", "v-model props", "reactivity loss", "Vue Router guards", "Vitest"]
related: ["react-development", "typescript-developer", "frontend-debugging", "unit-testing"]
defers_to: ["tdd", "engineering-core"]
---
# vue-development

## When to use
- A design must become Vue single-file components with typed props and emits.
- A value does not update because reactivity was lost (destructured reactive, replaced ref).
- Shared state or route guards must be organized with Pinia and Vue Router.

## When NOT to use
- A React codebase: use `react-development`.
- Plain markup or CSS issues with no component logic: use `html-css-development`.

## Procedure
1. Check package.json for Vue version (confirm 3.x vs 2), Vite or other bundler, TypeScript, Pinia/Vuex, test runner; match existing style (Options vs Composition API).
2. Use `<script setup>` with `defineProps`, `defineEmits` and types; one-way data down, events up; use `v-model` via `defineModel` or modelValue/update pattern.
3. Use `ref` for primitives and `reactive` for objects; keep reactivity with `toRefs`/`storeToRefs` when destructuring.
4. Prefer `computed` for derived values and `watch`/`watchEffect` only for side effects; clean up listeners in `onUnmounted`.
5. Give `v-for` stable `:key`; do not combine `v-if` with `v-for` on the same element.
6. Put shared state in Pinia stores with actions handling async loading and error states; configure router guards and lazy-loaded routes.
7. Profile with Vue DevTools before optimizing; use `v-memo`, `shallowRef` or virtual lists only where measured.
8. Test components with Vitest and Vue Test Utils by user-visible behavior.

## Output
SFC source files, store and route definitions, tests, and a note on state ownership and prop/emit contracts.

## Verify
- Tests pass for loading, error and empty states; no Vue warnings in console.
- Destructured store/props still update the UI when state changes.
- Lazy routes load and guards redirect as specified.
