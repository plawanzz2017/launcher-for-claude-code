---
name: security-testing
group: quality-assurance-testing
description: "Run authorized security tests on an application or API against OWASP ASVS/Top 10 checks and report evidenced findings. Pick it for scoped pentest-style verification only."
keywords_th: ["ทดสอบความปลอดภัย", "เจาะระบบที่ได้รับอนุญาต", "ตรวจช่องโหว่แอป", "OWASP", "ทดสอบสิทธิ์การเข้าถึง", "ทดสอบ SQL injection", "รายงานช่องโหว่"]
keywords_en: ["OWASP Top 10", "ASVS verification", "authorized pentest", "authorization bypass", "injection testing", "DAST scan", "API security Top 10"]
related: ["web-security", "threat-modeling", "vulnerability-management", "security-code-review"]
---
# security-testing

## When to use
- Verifying a web app or API against OWASP ASVS or Top 10 categories under a written, scoped authorization.
- Checking access control: horizontal and vertical privilege escalation, object-level authorization.
- Validating that a reported vulnerability is real and that its fix holds.

## When NOT to use
- Reviewing pending code changes for security flaws: use `security-code-review`.
- Designing threats before implementation: use `threat-modeling`.

## Procedure
1. Confirm written authorization, scope (hosts, accounts, time window), exclusions and contacts; stop if any is missing. Test only non-production or approved targets.
2. Use dedicated test accounts and synthetic data; keep credentials in environment variables or a vault, never in reports or scripts.
3. Map the attack surface: routes, parameters, roles, file uploads, third-party integrations; take inputs from a threat model if one exists.
4. Run test groups per ASVS chapter: authentication and session handling, access control, input validation (SQL/command/template injection, XSS), business logic, cryptographic and header configuration.
5. Use automated DAST (for example ZAP or Burp; confirm what is available and licensed) and then manually verify each hit to remove false positives.
6. Use non-destructive proofs only: no data deletion, no denial of service, no mass or social-engineering attacks.
7. Rate each finding (CVSS vector or the project's scale), with evidence, affected asset and recommended fix.
8. Retest after remediation and record the result.

## Output
A findings report: scope and authorization reference, test matrix by ASVS category, verified findings with severity, evidence, reproduction steps and fixes, plus a retest status.

## Verify
- Every request in the evidence falls inside the authorized scope and window.
- Each finding was manually reproduced, not copied from scanner output.
- Reports contain no real secrets or personal data.
