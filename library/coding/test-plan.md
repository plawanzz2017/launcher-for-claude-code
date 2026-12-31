---
name: test-plan
group: quality-assurance-testing
description: "Produces a release- or feature-level test plan: scope, items in/out, schedule, resources, environments, entry/exit/suspension criteria and a requirement traceability matrix."
keywords_th: ["แผนการทดสอบ", "ทำ test plan", "ขอบเขตการทดสอบ", "ตารางเวลาทดสอบ", "เกณฑ์เริ่มและหยุดทดสอบ", "แผนทดสอบก่อนปล่อย"]
keywords_en: ["test plan document", "test scope", "suspension criteria", "traceability matrix", "test schedule", "IEEE 829", "UAT plan"]
related: ["test-strategy", "test-case-generation", "requirements-traceability", "release-validation"]
defers_to: ["testplan"]
---
# test-plan

## When to use
- A release or sprint needs a written plan stating what will and will not be tested, by whom and when.
- A client or auditor requires a plan following an IEEE 829 style or ISO/IEC/IEEE 29119-3 structure (confirm which one applies).
- A project is adding a feature and the team must estimate testing effort.

## When NOT to use
- Choosing the organisation-wide testing approach: use `test-strategy`.
- Producing the individual test cases: use `test-case-generation`.

## Procedure
1. Identify the test items (build, version, modules) and the requirement IDs they cover; flag requirements that lack IDs.
2. Define scope: features in, features out, with a reason for each exclusion.
3. Select approaches per item (functional, regression, integration, performance, security) using the agreed risk ranking.
4. Specify environments, test data sources, accounts and tool versions; mark anything still to be confirmed.
5. Set entry criteria (build deployed, smoke test passed), exit criteria (coverage, open defects by severity) and suspension/resumption criteria (blocker defect, environment down).
6. Estimate effort per area, e.g. cases x average execution time plus retest allowance, and map to named roles and dates.
7. Build the traceability matrix: requirement ID -> test case IDs -> status.
8. List risks to the test effort, such as late builds or missing data, with mitigations.

## Output
A test plan document with scope, approach, environment, schedule, roles, criteria, risks and a traceability matrix.

## Verify
- Every in-scope requirement appears in the traceability matrix with at least one case.
- Entry, exit and suspension criteria are measurable and agreed.
- Effort and dates trace to stated assumptions, not guesses.
