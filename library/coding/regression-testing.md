---
name: regression-testing
group: quality-assurance-testing
description: "Selects and runs a regression suite after code changes, using change-impact analysis, baselines and defect-linked cases to catch broken existing behaviour. Use after fixes, upgrades or refactors."
keywords_th: ["ทดสอบถดถอย", "regression test", "ทดสอบซ้ำหลังแก้ไข", "ตรวจผลกระทบจากการแก้โค้ด", "ชุดทดสอบเดิม", "ทดสอบหลังอัปเกรด"]
keywords_en: ["regression suite", "change impact analysis", "retest after fix", "smoke and sanity", "baseline comparison", "test selection", "version upgrade testing"]
related: ["unit-testing", "end-to-end-testing", "test-automation", "defect-analysis"]
defers_to: ["testplan"]
---
# regression-testing

## When to use
- A bug fix, feature or refactor was merged and existing behaviour must be confirmed unchanged.
- A framework, library, database or OS upgrade is planned.
- A defect escaped to users and a permanent test is needed so it cannot recur.

## When NOT to use
- Designing new-feature test cases from scratch: use `test-case-generation`.
- Measuring speed or capacity under load: use `performance-testing`.

## Procedure
1. Get the diff or change list and identify touched modules, shared utilities, schemas, configs and dependencies.
2. Run impact analysis: trace callers and consumers of the changed code and map them to existing test cases through the traceability matrix.
3. Build the run set in tiers: smoke first, then tests for impacted areas, then the full suite when risk or time allows; record what was skipped and why.
4. Add a regression test for each fixed defect: it must fail on the old code and pass on the fix.
5. Establish the baseline by running the suite on the pre-change version; compare results, not just totals.
6. Triage each new failure as real regression, expected behaviour change (update the test with approval) or flaky (rerun and quarantine with an owner).
7. Check non-functional baselines affected by the change, such as response time or output files, against stored reference values.
8. Retire obsolete tests only with owner approval and record the reason.

## Output
Regression run report: change summary, selected-vs-skipped tests with reasons, pass/fail diff against baseline, new regression cases and a defect list.

## Verify
- The baseline run exists, so each failure is shown to be caused by the change.
- Every fixed defect has a test that fails without the fix.
- Skipped tests are listed with reasons, not silently dropped.
