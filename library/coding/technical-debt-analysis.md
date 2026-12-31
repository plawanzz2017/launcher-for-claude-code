---
name: technical-debt-analysis
group: programming-software-engineering
description: "Measure and rank technical debt in a codebase using complexity, churn hotspots, coverage and dependency age, then estimate principal and interest. Pick it to justify a refactoring budget."
keywords_th: ["หนี้ทางเทคนิค", "technical debt", "วิเคราะห์คุณภาพโค้ด", "จัดลำดับการ refactor", "โค้ดเก่า", "ความซับซ้อนของโค้ด", "hotspot"]
keywords_en: ["tech debt", "code hotspots", "cyclomatic complexity", "debt ratio", "code smells", "maintainability index", "churn analysis"]
related: ["code-refactoring", "dependency-management", "software-architecture", "backlog-prioritization"]
---
# technical-debt-analysis

## When to use
- A team says every change is slow or risky and wants evidence of where the debt sits.
- Planning a quarter and needing a ranked, costed list of refactoring items for stakeholders.
- Before a rewrite-or-refactor decision on a legacy module.

## When NOT to use
- Reviewing a single diff or PR: use `code-review`.
- Actually performing the restructuring: use `code-refactoring`.

## Procedure
1. Fix the scope (repos, modules, languages) and confirm which analyzers the team already runs (for example a linter, SonarQube, or coverage reports). Name any tool that must be confirmed rather than assuming it.
2. Collect metrics per module: cyclomatic complexity, duplication percentage, test coverage, file size, and dependency age or known CVEs.
3. Compute churn from `git log --since=12.months --name-only` and rank files by commits touched. Hotspots are files high in both churn and complexity.
4. Classify each item with the Fowler quadrant (deliberate or inadvertent, reckless or prudent) and a type: code, design, test, build, documentation, or dependency.
5. Estimate principal (hours to remediate) and interest (extra hours per month paid on that area, from bug and change history). Show the assumptions.
6. Compute a SQALE-style debt ratio: remediation cost / development cost of the module.
7. Rank by interest divided by principal, then adjust for risk (security, data loss, outage).
8. Propose the top items as small, testable refactoring tasks with an acceptance check each.

## Output
A debt register table (item, location, type, quadrant, principal, interest, priority) plus a short summary of the top hotspots and a recommended payoff order.

## Verify
- Every top item cites measured evidence (metric value or git history), not opinion.
- Hours estimates state their assumptions and a range.
- Hotspots really appear in both the churn list and the complexity list.
