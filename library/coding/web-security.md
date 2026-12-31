---
name: web-security
group: web-development-ui-ux
description: "Harden web apps against OWASP Top 10 issues: XSS, CSRF, injection, CORS, headers, cookies, uploads, dependencies. Use when building or hardening your own app; authorized testing only."
keywords_th: ["ความปลอดภัยเว็บ", "ป้องกัน xss", "csrf", "security header", "ช่องโหว่เว็บ", "owasp", "cors ผิด"]
keywords_en: ["owasp top 10", "xss csrf", "content security policy", "cors misconfiguration", "security headers", "sql injection", "secure cookies"]
related: ["security-code-review", "threat-modeling", "authentication-design", "security-testing"]
---
# web-security

## When to use
- Designing or hardening a web app you own before release.
- Fixing a reported XSS, CSRF, injection or CORS finding in your own system.
- Setting response headers and cookie policy for a new deployment.

## When NOT to use
- Login, session and MFA design: use `authentication-design`.
- Active scanning or exploitation: use `security-testing`, only with written authorization.

## Procedure
1. Map entry points: forms, query params, headers, file uploads, webhooks, API routes; note trust boundaries.
2. Injection: parameterized queries only; no string-built SQL, shell or template input.
3. XSS: context-aware output encoding, avoid `innerHTML` and `dangerouslySetInnerHTML` on untrusted data, sanitize rich text with a maintained library.
4. Set headers: `Content-Security-Policy` (start with report-only, then enforce), `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, frame-ancestors, `Referrer-Policy`.
5. Cookies: `HttpOnly`, `Secure`, `SameSite`; protect state-changing requests with CSRF tokens or SameSite plus origin checks.
6. CORS: explicit origin allowlist, never reflect `Origin` with credentials enabled.
7. Uploads and server-side fetches: validate type and size, store outside web root, block internal address ranges to prevent SSRF.
8. Run a dependency audit (`npm audit` or equivalent) and review findings; keep secrets in environment storage, never in the repo.

## Output
Findings table (OWASP category, location, risk, fix, status) plus the patched code and header configuration.

## Verify
- Response headers checked on the deployed URL match the intended policy.
- Injection and XSS test strings on your own DEV instance are neutralized.
- Dependency audit shows no unreviewed high or critical issues.
