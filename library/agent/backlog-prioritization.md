---
name: backlog-prioritization
group: project-workflow-automation
description: "Rank product or project backlog items using scoring models such as WSJF, RICE or MoSCoW, with dependencies considered. Use when deciding what to build first or grooming before planning."
keywords_th: ["จัดลำดับความสำคัญ backlog", "เรียงงานก่อนหลัง", "ให้คะแนนงาน", "งานค้าง", "ตัดสินใจทำอะไรก่อน", "grooming backlog", "มูลค่าธุรกิจ"]
keywords_en: ["WSJF", "RICE score", "MoSCoW", "backlog grooming", "value vs effort", "cost of delay", "refinement"]
related: ["sprint-planning", "bug-triage", "dependency-tracking", "requirements-analysis"]
---
# backlog-prioritization

## When to use
- The backlog has grown and the team needs an agreed ranked order.
- Stakeholders compete for capacity and a transparent score is needed to arbitrate.
- Refinement before sprint planning needs items sized and ordered.

## When NOT to use
- Committing ranked items into an iteration: use `sprint-planning`.
- Triaging defects by severity and reproducibility: use `bug-triage`.

## Procedure
1. Export the backlog with ID, title, requester, type (feature, bug, debt) and current estimate; remove duplicates and stale items.
2. Pick one model and state why: RICE = (Reach x Impact x Confidence) / Effort; WSJF = Cost of Delay / Job Size, where Cost of Delay = user-business value + time criticality + risk reduction. MoSCoW suits fixed-scope releases.
3. Define scales for each factor in writing (for example Impact 0.25 to 3) so scorers use the same meaning.
4. Score with the product owner and engineering together; record confidence separately and mark guesses.
5. Sort by score, then adjust for hard dependencies: an item cannot rank above a prerequisite it needs.
6. Run a sensitivity check: change the top two uncertain inputs by one step and note which items swap places.
7. Record the rationale for any manual override of the score, with the decision owner's name.
8. Publish the ranked list and the approval date.

## Output
A ranked backlog table: rank, ID, score components, final score, dependency, override note, owner; plus a short list of items deferred or rejected with reasons.

## Verify
- Recomputing the score from the listed components reproduces the stored score for every row.
- No item sits above a prerequisite that it depends on.
- Every manual override has a named approver and a written reason.
