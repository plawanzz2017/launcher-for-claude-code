---
name: bug-triage
group: quality-assurance-testing
description: "Triage incoming bug reports: reproduce, dedupe, set severity and priority separately, and assign an owner. Use when a defect queue needs ordering before fixes start."
keywords_th: ["คัดแยกบั๊ก", "จัดลำดับความสำคัญบั๊ก", "ระดับความรุนแรง", "บั๊กซ้ำ", "รายงานบั๊ก", "ทำซ้ำบั๊ก"]
keywords_en: ["bug triage", "severity vs priority", "duplicate bug", "repro steps", "bug backlog grooming", "regression suspect"]
related: ["defect-analysis", "issue-tracking", "root-cause-analysis", "regression-testing"]
defers_to: ["diagnose"]
---
# bug-triage

## When to use
- A tracker has 40 new reports after a release and someone must decide what gets fixed first.
- A report says "app crashes sometimes" with no steps, build number, or environment.
- Two reports share one stack trace and you suspect a duplicate.

## When NOT to use
- Finding the cause of a specific failure: use `root-cause-analysis`.
- Measuring defect trends across a release: use `defect-analysis`.

## Procedure
1. Check each report has build/version, OS/browser, environment (DEV/UAT/PROD), expected vs actual result, and attachments (logs, screenshot). Mark missing fields and request them.
2. Reproduce on the reported build. Record the repro rate (e.g. 3 of 5 runs) and the exact data used. If it cannot be reproduced, mark "Cannot reproduce" and do not close it silently.
3. Deduplicate: search by exception type, top stack frames, error code, and affected screen. Link duplicates to one master issue.
4. Set severity (impact: data loss, crash, security, wrong result, cosmetic) separately from priority (urgency to the business). Justify each in one sentence.
5. Identify the regression window: last known good build vs first bad build; use `git bisect` where the history allows.
6. Route suspected security or data-exposure bugs to a private channel, not the public tracker.
7. Assign component, owner, target release, and a workaround if one exists.

## Output
A triaged list (table or tracker export) with columns: ID, title, severity, priority, repro rate, build found, regression Y/N, duplicate-of, owner, target release, next action.

## Verify
- Every item has severity and priority set independently, with a stated reason.
- Each "Fixed" or "Closed" candidate has repro steps another person can follow.
- No two open items share the same root symptom or stack signature.
