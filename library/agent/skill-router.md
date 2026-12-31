---
name: skill-router
group: ai-ml-agent-engineering
description: "Picks the right skill for a request by matching intent, permissions, available tools and desired output, and returns a ranked list with reasons. Pick it when several skills could apply."
keywords_th: ["เลือก skill", "จัดเส้นทางคำขอ", "จับคู่ skill", "เลือกเครื่องมือให้เหมาะกับงาน", "จัดอันดับ skill", "skill ซ้ำซ้อน", "ตรวจเจตนาผู้ใช้", "routing คำสั่ง"]
keywords_en: ["skill selection", "intent matching", "trigger matching", "skill ranking", "disambiguation", "routing table", "skill conflict", "capability matching"]
related: ["tool-router", "model-routing", "agent-orchestrator", "tool-call-validation"]
---
# skill-router

## When to use
- A user request could fit several registry skills (for example a spreadsheet task that is also a report) and one must be chosen.
- A skill keeps being triggered wrongly, and its trigger text and boundaries need tuning.
- A routing table must be built or audited for a registry with overlapping skills.

## When NOT to use
- Choosing among callable functions or APIs inside one step: use `tool-router`.
- Choosing which language model to call: use `model-routing`.

## Procedure
1. Parse the request into intent (verb), object (what is acted on), constraints (language, format, deadline) and desired deliverable.
2. Check permissions first: if the action is destructive or outward-facing, note the approval it needs before any skill is chosen.
3. Check which tools and files are actually available in the session. Do not rank a skill whose required inputs are missing; name the missing input instead.
4. Match against each candidate's description, keywords and When NOT to use lines. Score on intent match, object match and deliverable match.
5. Apply precedence: main skills and project instructions win over a registry skill on conflict, and the registry skill runs only where it does not conflict.
6. Return the top choice and at most two alternates, each with a one-line reason and the reason for rejecting near misses.
7. Maintain a labeled query set (request, expected skill) and track top-1 and top-3 accuracy per revision.

## Output
A ranked list (skill, score, reason, missing inputs, approval needed) plus the chosen skill, and optionally an updated trigger text with a test query set.

## Verify
- The chosen skill's When NOT to use does not exclude the request.
- Every rejected near miss has a stated reason tied to intent, object or deliverable.
- Top-1 accuracy on the labeled query set does not drop after a trigger text change.
