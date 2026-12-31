---
name: ai-system-documentation
group: ai-governance-enterprise-security
description: "Produce traceable documentation for an AI system: purpose, data, model versions, evaluations, limits, oversight and change history, as model card plus system record."
keywords_th: ["เอกสารระบบ AI", "model card", "บันทึกข้อมูลที่ใช้ฝึก", "ข้อจำกัดของโมเดล", "ประวัติการเปลี่ยนแปลงโมเดล", "เอกสารสำหรับผู้ตรวจสอบ", "คู่มือผู้ดูแลระบบ AI"]
keywords_en: ["model card", "datasheet for datasets", "system card", "intended use and limitations", "change log", "technical file", "version lineage"]
related: ["technical-documentation", "model-governance", "compliance-mapping", "software-documentation"]
---
# ai-system-documentation

## When to use
- A model or LLM application is going to production and governance requires a model card and system record.
- An auditor or customer requests a technical file describing data, evaluation and oversight.
- Prompts, models or retrieval sources changed repeatedly and no one can reconstruct which version produced a given output.

## When NOT to use
- General software or API documentation: use `software-documentation`.
- Deciding which regulations apply: use `compliance-mapping`.

## Procedure
1. Identify the system, accountable owner, deployment contexts and users. State intended use and explicitly prohibited uses.
2. Record the model lineage: provider, model ID, version or snapshot date, fine-tune base and adapter, with how each is pinned. Mark unknown items as unknown, never guess.
3. Document data in datasheet style: sources, collection basis, personal data categories, licenses, preprocessing, known gaps.
4. Summarize evaluations with metric, dataset, date, sample size and interval, covering accuracy, hallucination rate, bias results and security tests, each linked to the underlying report.
5. Describe architecture and controls: prompts, tools and permissions, retrieval sources, guardrails, human approval gates, logging and retention.
6. State limitations, failure modes seen in testing and residual risks accepted, with the approver.
7. Keep a change log tied to version control: what changed, why, re-evaluation done, sign-off.
8. Set review cadence and triggers for updating the document.

## Output
A versioned document set: model card, system record, data sheet, and change log, each with owner, date and links to evidence.

## Verify
- The recorded model and prompt versions can be matched to deployed configuration.
- Every metric quoted links to a report containing its dataset and sample size.
- No section contains an unexplained blank or an unsourced claim.
