---
name: security-code-review
group: programming-software-engineering
description: "Audit source code you are authorized to review for injection, authn/authz flaws, secrets and unsafe dependencies, mapped to OWASP and CWE with fixes. Pick it for security-focused code audits."
keywords_th: ["ตรวจสอบความปลอดภัยของโค้ด", "หาช่องโหว่ในซอร์สโค้ด", "SQL injection", "ตรวจสิทธิ์การเข้าถึง", "รหัสลับในโค้ด", "ตรวจ dependency มีช่องโหว่"]
keywords_en: ["secure code review", "OWASP Top 10", "CWE mapping", "injection flaws", "broken access control", "hardcoded secrets", "SAST findings", "dependency CVE"]
related: ["threat-modeling", "secrets-management", "web-security"]
---
# security-code-review

## When to use
- A pending change or a repository you own or are authorized to audit needs a security pass before release.
- A SAST or dependency scanner reported findings that must be triaged as real or false positive.
- A new login, file upload, payment or admin feature was added and its trust boundaries must be checked.

## When NOT to use
- General correctness and style review: use `code-review`.
- Attacking a running system or testing it live: use `security-testing`, only with written authorization.

## Procedure
1. Confirm scope and authorization, the language and framework, and what the application protects. Do not review code outside the agreed scope.
2. Map entry points and trust boundaries: routes, message consumers, file and environment inputs, deserialization, and outbound calls. Mark which data is attacker-controlled.
3. Trace tainted input to sinks: SQL and ORM raw queries (CWE-89), shell and process calls (CWE-78), template and HTML output (CWE-79), file paths (CWE-22), URL fetches (CWE-918), deserialization (CWE-502). Verify parameterization or encoding actually applies on every path.
4. Check authentication and authorization on each route: server-side enforcement, object-level ownership checks (IDOR), role checks, session and token handling, CSRF protection, rate limiting.
5. Search for secrets and weak crypto: keys or tokens in code, config or history, weak hashing for passwords, hardcoded IVs, disabled TLS verification. Report the location only, never reproduce the secret value.
6. Review dependencies against the lockfile and the advisory source the team uses; confirm reachability before rating severity.
7. Rate each finding by impact and exploitability, with CWE or OWASP category, `file_path:line_number`, and a specific remediation.
8. State what was not reviewed.

## Output
A findings report ordered by severity, each with location, category, attacker scenario, fix, and a list of out-of-scope or unreviewed areas.

## Verify
- Each reported finding has a traceable path from attacker-controlled input to the sink, or is labeled as hardening.
- Authorization was checked on the server side for every state-changing route, not inferred from UI.
- No secret value appears in the report, and recommended fixes include rotation where a secret was exposed.
