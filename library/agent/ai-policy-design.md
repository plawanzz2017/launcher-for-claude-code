---
name: ai-policy-design
group: ai-governance-enterprise-security
description: "Design an organisational AI policy: acceptable use, data rules, approval tiers, roles and enforcement. Use when a company must govern employee and system use of generative AI or ML."
keywords_th: ["นโยบาย AI", "การใช้ AI ในองค์กร", "ข้อกำหนดการใช้ generative AI", "ร่างนโยบาย", "ผู้รับผิดชอบ AI", "ข้อมูลที่ห้ามใส่ AI", "การอนุมัติใช้ AI"]
keywords_en: ["AI acceptable use policy", "generative AI policy", "AI governance framework", "approval tiers", "data classification rules", "AI policy template", "policy exceptions"]
related: ["ai-risk-assessment", "model-governance", "compliance-mapping", "policy-writer"]
---
# ai-policy-design

## When to use
- A company has no written rule on staff use of ChatGPT-style tools or Claude and needs an acceptable use policy.
- An existing policy must add approval tiers for customer-facing AI features.
- Leadership wants policy statements traced to standards such as ISO/IEC 42001 or NIST AI RMF.

## When NOT to use
- Scoring risks of one specific system: use `ai-risk-assessment`.
- Drafting non-AI HR or procurement policies: use `policy-writer`.

## Procedure
1. Gather inputs: data classification scheme, existing security and privacy policies, regulatory obligations (PDPA and sector rules, to be confirmed), and current AI tools in use.
2. Define scope and terms: which tools, users, data and vendors are covered; separate approved, restricted and prohibited uses.
3. Set data rules per classification: what may never enter external AI tools (personal data, secrets, client confidential), and which approved tools may take which class.
4. Create approval tiers by risk (low: internal drafting; high: decisions affecting people), each with required reviewers and evidence.
5. Assign roles: policy owner, system owners, reviewers, incident contact, with RACI.
6. Specify human oversight, logging, vendor due-diligence checks, incident reporting and exception process with expiry.
7. Map each clause to the standard control it satisfies and define how compliance is tested (sampling, tool audit logs).

## Output
A policy document with numbered clauses, an approval-tier table, a RACI table, a clause-to-standard mapping and a rollout and review schedule.

## Verify
- Every clause is testable: it names who does what and what evidence exists.
- No clause conflicts with the existing security or privacy policy.
- Each prohibited use has an enforcement mechanism, not only a statement.

## Limits
Not legal advice. Legal counsel, the data protection officer and HR must review wording, employee obligations and disciplinary provisions before adoption.
