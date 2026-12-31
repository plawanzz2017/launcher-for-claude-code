---
name: zero-trust-design
group: cybersecurity-it-infrastructure
description: "Design a zero trust architecture per NIST SP 800-207 and the CISA maturity model: policy points, segmentation, identity and device posture. Use when replacing perimeter-based trust."
keywords_th: ["ซีโร่ทรัสต์", "zero trust", "ออกแบบสถาปัตยกรรมความปลอดภัย", "ไมโครเซกเมนต์", "ยืนยันตัวตนทุกครั้ง", "เลิกเชื่อใจเครือข่ายภายใน", "สถาปัตยกรรมไม่ไว้ใจใคร"]
keywords_en: ["NIST SP 800-207", "microsegmentation", "policy enforcement point", "ZTNA", "CISA maturity model", "least privilege", "continuous verification", "device posture"]
related: ["access-control-design", "identity-access-management", "network-design", "authentication-design"]
---
# zero-trust-design

## When to use
- An organization with a flat internal network wants to move from implicit trust to per-request verification.
- You must map an existing VPN-based remote access design to ZTNA with device posture checks.
- A review asks for a roadmap against the five CISA Zero Trust Maturity Model pillars (Identity, Devices, Networks, Applications and Workloads, Data).

## When NOT to use
- Reviewing a single firewall rule set: use `firewall-policy-review`.
- Designing only user login and MFA flows: use `authentication-design`.

## Procedure
1. Confirm written authorization and scope (sites, tenants, business units) before collecting any inventory.
2. Build the protect surface: list critical data, applications, assets and services (DAAS) and the flows between them from flow logs or firewall logs.
3. Score each CISA pillar (Traditional, Initial, Advanced, Optimal) with evidence, not self-assessment.
4. Define the NIST SP 800-207 logical components: policy engine, policy administrator, policy enforcement points, and their signal inputs (IdP, EDR, CMDB, threat feeds).
5. Write access policies as subject + device state + resource + context, with default deny. Find service accounts, legacy protocols (NTLM, SMB, unauthenticated LDAP) and break-glass accounts that cannot meet them.
6. Sequence segmentation in phases: monitor-only, then enforce per application group, with a rollback step for each.
7. Name the failure modes: policy engine outage (fail open or closed?), certificate expiry, and latency added to user sessions.

## Output
A design document with the protect-surface table, pillar maturity scorecard, policy matrix, phased migration plan with rollback, and an exceptions list with owners.

## Verify
- Every enforcement point has a stated fail-open or fail-closed behavior.
- Each flow in the logs is covered by a policy or listed as an exception.
- No phase lacks a tested rollback and a named approver.
