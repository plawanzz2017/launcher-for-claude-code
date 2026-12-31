---
name: threat-modeling
group: cybersecurity-it-infrastructure
description: "Build a threat model of a system with data flow diagrams, STRIDE analysis, trust boundaries and ranked mitigations. Use when designing or reviewing an architecture before or during authorized assessment."
keywords_th: ["วิเคราะห์ภัยคุกคาม", "โมเดลภัยคุกคาม", "แผนภาพการไหลของข้อมูล", "ขอบเขตความเชื่อถือ", "ประเมินความเสี่ยงระบบ", "ออกแบบความปลอดภัย"]
keywords_en: ["STRIDE", "data flow diagram", "trust boundary", "attack tree", "MITRE ATT&CK mapping", "PASTA", "LINDDUN privacy"]
related: ["security-assessment", "zero-trust-design", "risk-register", "web-security"]
---
# threat-modeling

## When to use
- A new service, API or network segment is being designed and needs threats identified before build.
- An existing architecture is changing (new third-party integration, new internet exposure) and you need to know what new attack paths appear.
- A pentest or audit needs a documented threat basis to justify test scope and control gaps.

## When NOT to use
- Ranking scanner findings on running hosts: use `vulnerability-management`.
- Checking a code diff for bugs: use `security-code-review`.

## Procedure
1. Confirm scope, system owner and authorization; list assets worth protecting (data stores, credentials, admin functions).
2. Draw a level-0 and level-1 data flow diagram: external entities, processes, data stores, data flows. Mark trust boundaries (internet/DMZ/internal, tenant, privilege change).
3. Apply STRIDE to every element and every flow that crosses a boundary: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. Use LINDDUN if privacy is the focus.
4. Write each threat as: actor, entry point, action, impact, existing control.
5. Map threats to MITRE ATT&CK techniques or CAPEC where a match exists; leave blank rather than force a mapping.
6. Rate each threat with a stated scheme (likelihood x impact, or DREAD if the team uses it) and say which.
7. Propose mitigations: eliminate, reduce, transfer, accept. Name the concrete control (mTLS, input validation, rate limit, log source).
8. Record assumptions and out-of-scope items.

## Output
A threat register (ID, element, STRIDE category, scenario, rating, mitigation, owner, status) plus the DFD saved as a local file under `docs\`.

## Verify
- Every trust-boundary crossing in the DFD has at least one threat or an explicit "none, because" note.
- Every high-rated threat has a mitigation or a signed acceptance.
- Walking one real attack path end to end through the diagram does not reveal an unmodeled component.
