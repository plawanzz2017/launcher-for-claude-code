---
name: requirements-traceability
group: project-workflow-automation
description: "Build a requirements traceability matrix linking requirement IDs to design, code, test cases and defects, with coverage and orphan checks. Pick it to prove every requirement is built and tested."
keywords_th: ["ตารางสืบย้อนความต้องการ", "ติดตามความต้องการ", "เชื่อมความต้องการกับเทสต์", "ครอบคลุมความต้องการ", "rtm", "ความต้องการที่ตกหล่น"]
keywords_en: ["RTM", "traceability matrix", "requirement coverage", "bidirectional traceability", "orphan requirements", "impact analysis", "test coverage by requirement"]
related: ["requirements-analysis", "test-plan", "test-case-generation", "work-breakdown-structure"]
defers_to: ["testplan"]
---
# requirements-traceability

## When to use
- Proving to a customer or auditor that each requirement has a design item and passing test.
- Assessing which tests and components a changed requirement affects.
- Finding requirements with no test or tests with no requirement before release.

## When NOT to use
- Requirements are still being elicited or clarified: use `requirements-analysis`.
- Deciding which test layers are needed: use `test-plan`.

## Procedure
1. Collect the requirement source (spec, contract, user stories) and give each requirement a unique, stable ID; split compound requirements so each is testable.
2. Define the trace columns: requirement ID, source, priority, design element, work item or code module, test case ID, test result, defect ID, status.
3. Trace forward (requirement to design to code to test) and backward (test and code back to a requirement).
4. Link by IDs in the tracker or spreadsheet, not by free-text descriptions; use lookup formulas or queries so links stay consistent.
5. Flag orphans: requirements without tests, and tests or code without a requirement (possible gold plating).
6. Compute coverage: tested coverage = requirements with at least one linked test / total requirements; passed coverage counts only latest passing results.
7. Run impact analysis on change requests by listing every linked item and re-open affected tests.
8. Freeze a versioned baseline at each release and record who approved changes after it.

## Output
Versioned traceability matrix, orphan list, coverage summary (tested and passed percentages by priority), and change impact list.

## Verify
- Every requirement ID appears once and every link target ID exists.
- Coverage counts match a recount from the raw matrix rows.
- Each failed or missing test is visible in the summary, not hidden by averages.
