---
name: testplan
description: Which tests a program needs, where they live and when they run. Use when a project has no tests, or to decide whether a change needs one.
---
# testplan
| Layer | Checks | When |
|---|---|---|
| unit | one rule or calculation, no network or disk | every change |
| integration | real database, files, HTTP between parts | before merge |
| smoke / e2e | the 3-5 paths a user cannot do without, in a headless browser | before release |
| regression | one test per fixed bug, failing before the fix | with the fix |
- Tests live in `tests/`, named after the behaviour they protect.
- New logic without a test is not finished. Layout and wording need no test.
- A test cleans up what it created and never touches real data.
