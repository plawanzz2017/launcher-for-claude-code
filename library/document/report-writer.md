---
name: report-writer
group: document-office-automation
description: "Write a structured business or technical report from supplied data and notes: executive summary, findings, recommendations, numbered tables and sourced figures. Use for periodic or one-off reports."
keywords_th: ["เขียนรายงาน", "รายงานสรุป", "รายงานประจำเดือน", "สรุปผู้บริหาร", "รายงานผลการดำเนินงาน", "จัดทำรายงาน", "ข้อเสนอแนะ"]
keywords_en: ["write report", "executive summary", "findings and recommendations", "monthly report", "technical report", "report outline", "sourced figures", "report structure"]
related: ["executive-reporting", "project-status-report", "technical-documentation", "document-formatting"]
---
# report-writer

## When to use
- A monthly operations report must be built from spreadsheets and team notes.
- An investigation or audit needs findings, evidence and recommendations in a formal document.
- A technical study must be turned into a report a non-specialist can approve.

## When NOT to use
- The deliverable is a short status update on one project: use `project-status-report`.
- The audience is the board and needs a one-page brief: use `executive-reporting`.

## Procedure
1. Define the reader, the decision the report supports, the period covered and the length limit.
2. Draft the outline: executive summary, background and scope, method and data sources, findings, analysis, recommendations, appendices.
3. Pull figures from the source files with a script, not by retyping; record file name, sheet or table, and as-of date for each figure.
4. Compute derived metrics explicitly and state formulas, for example variance % = (actual - plan) / plan, and say how divide-by-zero cases are shown.
5. Write findings as claim, evidence, implication; keep each claim tied to a numbered table or figure.
6. Write recommendations with owner, action, due date and expected effect; separate facts from opinion.
7. Write the executive summary last, using only numbers that appear in the body.
8. Apply heading styles, numbered tables and figures, a table of contents and consistent number and date formats.

## Output
A formatted report file with sources listed, plus a short list of assumptions, data gaps and open questions.

## Verify
- Each number in the executive summary equals the number in the body table and its source file.
- Table and figure numbers and cross-references resolve, and totals sum correctly.
- Every recommendation traces back to a stated finding.
