---
name: debugging
group: programming-software-engineering
description: "Find and fix the cause of a failing program: reproduce, isolate with bisection and logs, form a hypothesis, fix, and add a regression test. Pick it for crashes, wrong output and flaky behavior."
keywords_th: ["แก้บั๊ก", "โปรแกรมพัง", "หาสาเหตุ error", "ดีบั๊กโค้ด", "เกิด exception", "ผลลัพธ์ไม่ถูกต้อง", "บั๊กเกิดบางครั้ง"]
keywords_en: ["bug fix", "stack trace", "reproduce bug", "git bisect", "flaky test", "root cause", "regression test", "breakpoint"]
related: ["root-cause-analysis", "bug-triage", "frontend-debugging", "unit-testing"]
defers_to: ["diagnose"]
---
# debugging

## When to use
- A program throws an exception, returns wrong values or crashes, and the cause is not yet known.
- A test or behavior fails intermittently (race condition, ordering, time, shared state).
- Something worked in the previous release and a regression must be located.

## When NOT to use
- Slowness without errors: use `performance-optimization`.
- Ranking and assigning reported defects: use `bug-triage`.

## Procedure
1. Capture the symptom exactly: error text, full stack trace, inputs, environment, version, and expected versus actual result.
2. Reproduce reliably with the smallest input. For flaky cases, pin seeds, clock and concurrency, then loop the run many times to learn the failure rate.
3. Narrow the location: read the stack trace from the first frame in your own code; use `git bisect` between a known good and bad commit; compare working and failing inputs.
4. Form a written hypothesis that predicts something observable, then test it with a debugger breakpoint, targeted logging or an assertion. Change one variable at a time.
5. Confirm the root cause, not the trigger: ask why the bad state could arise (unvalidated input, shared mutable state, wrong assumption about an API, off-by-one, encoding or time zone).
6. Write a failing regression test first, make the minimal fix, and confirm the test now passes.
7. Search for the same pattern elsewhere in the codebase and fix or report siblings.
8. Remove temporary logging and record cause, fix and prevention in the commit message.

## Output
A root-cause statement, the minimal patch, a regression test that fails before and passes after, and a list of related places checked.

## Verify
- The regression test fails on the original code and passes on the fixed code.
- The original reproduction case, run repeatedly, no longer fails, and the full suite still passes.
- The explanation accounts for every symptom reported, not only the first one.
