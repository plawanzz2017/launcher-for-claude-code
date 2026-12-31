---
name: sit-execution
group: code-skill
description: "Plan and run System Integration Testing across connected systems: interface inventory, test data, end-to-end scenarios, failure paths, defect log and exit decision. Use before handing a release to UAT."
keywords_th: ["ทดสอบ SIT", "ทดสอบการเชื่อมต่อระบบ", "ทดสอบระหว่างระบบ", "เกณฑ์ผ่าน SIT"]
keywords_en: ["SIT", "system integration testing", "interface testing", "end-to-end scenario", "exit criteria"]
related: ["integration-testing", "end-to-end-testing", "api-testing", "regression-testing"]
defers_to: ["testplan"]
---
# sit-execution

## When to use
- A release touches two or more systems and must be proven together before UAT.
- An interface, file exchange or message flow between systems has changed.
- A SIT test cycle needs a plan, a result log and a pass or fail decision.

## When NOT to use
- Testing one module or service alone: use `integration-testing`.
- Business users accepting the release: use `uat-signoff`.

## Procedure
1. List every interface in scope: source, target, protocol, data, direction, owner and environment.
2. Confirm the SIT environment is not production and that test accounts and data are approved for it.
3. Write entry criteria: build version deployed, unit and integration tests passing, dependent systems available.
4. Write scenarios that follow real business flows across systems, each with expected data in every system.
5. Add failure paths: target unavailable, timeout, duplicate message, malformed data, retry and reconciliation.
6. Run each scenario and record build, time, tester, actual result and evidence. Tag any test data so it can be traced.
7. Log defects with severity, owner and interface. Retest fixes, then rerun affected scenarios.
8. Reconcile record counts and totals between source and target after the batch or flow finishes.
9. Compare results with the exit criteria and state pass, conditional pass or fail, listing every open defect.

## Output
Interface list, scenario results with evidence, defect log, reconciliation totals and the exit decision.

## Verify
Every interface has at least one normal and one failure scenario, totals tie out between systems, and no critical defect is open at a pass decision.
