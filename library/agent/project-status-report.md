---
name: project-status-report
group: project-workflow-automation
description: "Compile a periodic project status report with RAG ratings, schedule and cost metrics, risks, decisions needed and next steps. Use for weekly or monthly sponsor updates."
keywords_th: ["รายงานสถานะโครงการ", "รายงานความคืบหน้า", "สถานะ RAG", "สรุปประจำสัปดาห์", "รายงานผู้บริหาร", "ความคืบหน้างาน"]
keywords_en: ["weekly status report", "RAG status", "progress report", "SPI CPI summary", "one-page status", "sponsor update"]
related: ["executive-reporting", "milestone-tracking", "stakeholder-update", "risk-register"]
defers_to: ["worklog"]
---
# project-status-report

## When to use
- A weekly or monthly report is due to the sponsor or steering committee.
- A project turned Amber or Red and the report must state cause, impact and recovery.
- Several workstreams must be consolidated into one consistent status view.

## When NOT to use
- A short message to one audience about a single change: use `stakeholder-update`.
- Board-level financial or KPI reporting: use `executive-reporting`.

## Procedure
1. Fix the reporting period and the data sources (task tracker, issue log, budget sheet, risk register); name the as-of date.
2. Pull accomplishments completed in the period and compare with what the previous report promised.
3. Compute schedule and cost health: SPI = EV / PV, CPI = EV / AC, milestone slip in working days against the baseline.
4. Assign RAG per dimension (schedule, cost, scope, quality, resources) using written thresholds, for example SPI below 0.9 is Red; confirm thresholds with the sponsor.
5. List top risks and open issues with owner, due date and mitigation, taken from the registers, not rewritten from memory.
6. List decisions or approvals needed with the requester, the deadline and the consequence of delay.
7. State next-period plan and any baseline change requests.
8. Keep wording factual: a number, a date or an owner in every line, and no unexplained Green when metrics say otherwise.

## Output
A one- to two-page report: overall RAG, dimension RAG table, metrics, accomplishments, next steps, top risks and issues, decisions required.

## Verify
- Every figure traces to a named source and as-of date.
- RAG colors agree with the written thresholds and the computed metrics.
- Items promised in the last report are shown as done, slipped (with reason) or dropped.
