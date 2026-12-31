---
name: legacy-code-migration
group: programming-software-engineering
description: "Plan and execute incremental migration of legacy code to a new language, framework or runtime using characterization tests and strangler-fig cutover. Use for risky rewrites or end-of-life stacks."
keywords_th: ["ย้ายระบบเก่า", "migrate โค้ด legacy", "อัปเกรดเวอร์ชัน framework", "เขียนระบบใหม่แทนของเดิม", "แปลงโค้ดเก่า", "ระบบ end of life"]
keywords_en: ["strangler fig", "characterization tests", "golden master", "branch by abstraction", "framework upgrade", "parallel run", "cutover plan"]
related: ["code-refactoring", "schema-conversion", "database-migration", "technical-debt-analysis"]
defers_to: ["tdd", "engineering-core"]
---
# legacy-code-migration

## When to use
- Moving an end-of-life runtime or framework (e.g. an old .NET, PHP, Python 2 or Java version) to a supported one.
- Replacing a poorly understood module without stopping the live system.
- Estimating whether to refactor in place or rewrite.

## When NOT to use
- Restructuring code with no platform change: use `code-refactoring`.
- Moving only database engines or schemas: use `database-migration`.

## Procedure
1. Inventory the system: entry points, runtime and library versions, build process, external integrations, scheduled jobs, and who calls it. Mark unknowns to confirm with owners.
2. Add characterization tests (golden master) that record current outputs for real inputs, including edge cases and error paths, before changing anything.
3. Choose the strategy: strangler fig behind a router or facade, or branch by abstraction around the module. Avoid big-bang rewrites unless the system is small.
4. Find seams (interfaces, config, dependency injection points) and break hard dependencies minimally to make slices testable.
5. Migrate one vertical slice at a time, smallest and lowest risk first, keeping old and new behind a feature flag.
6. Run old and new in parallel (shadow traffic or batch replay) and diff outputs; investigate every mismatch as either a bug or an intentional change.
7. Plan data migration as reversible steps and write the cutover and rollback runbook. Retire legacy code only after explicit approval.

## Output
- Migration plan: inventory, slice order, risks, flag names, cutover and rollback steps.
- Characterization test suite and the code for the migrated slices.
- Mismatch report from parallel runs.

## Verify
- Characterization tests pass on both old and new implementations for the migrated slice.
- Parallel-run diff is empty or every difference is documented and approved.
- Flipping the flag back restores old behavior without data loss.
