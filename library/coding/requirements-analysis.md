---
name: requirements-analysis
group: programming-software-engineering
description: "Turns vague software requests into testable, traceable requirements with acceptance criteria, scope limits and open questions. Pick it before design or coding starts on a new feature."
keywords_th: ["วิเคราะห์ความต้องการ", "เก็บ requirement", "เขียน user story", "เกณฑ์การยอมรับ", "ขอบเขตงาน", "สเปกฟีเจอร์", "ความต้องการระบบ"]
keywords_en: ["user stories", "acceptance criteria", "functional requirements", "non-functional requirements", "scope definition", "Given When Then", "MoSCoW"]
related: ["requirements-traceability", "business-analysis", "software-architecture", "system-design"]
defers_to: ["engineering-core"]
---
# requirements-analysis

## When to use
- A feature request arrives as one vague sentence and must become buildable work items.
- Existing code must change and the impact on current behavior has to be stated up front.
- Stakeholders disagree on scope and the decisions need to be written down.

## When NOT to use
- Choosing components, data stores or deployment shape: use `software-architecture` or `system-design`.
- Mapping requirements to tests after the fact: use `requirements-traceability`.

## Procedure
1. Collect sources: the request text, tickets, existing code paths, and current behavior observed in the running system.
2. Identify actors and goals; write each need as a story: "As a <actor> I want <capability> so that <outcome>".
3. Give every requirement an ID (for example REQ-001), one testable statement using "shall", and a priority (MoSCoW).
4. Add acceptance criteria in Given/When/Then form, including at least one failure or boundary case per requirement.
5. Capture non-functional requirements with measurable thresholds: latency percentile, throughput, availability, data retention, security and audit needs. Mark any figure not supplied as "to be confirmed", never invent it.
6. Read the affected code and list touched modules, public interfaces, data formats and backward-compatibility constraints.
7. Record explicit out-of-scope items, assumptions, dependencies and open questions with an owner.
8. Check for conflicts, ambiguity words ("fast", "user-friendly", "etc.") and duplicates.

## Output
A requirements document: ID table with priority and acceptance criteria, non-functional section, impact list of affected code, out-of-scope list, and an open-questions list.

## Verify
- Every requirement can be proven pass or fail by a concrete test or observation.
- No requirement contains an unquantified adjective.
- Each stated code impact points to a real file or interface you opened.
