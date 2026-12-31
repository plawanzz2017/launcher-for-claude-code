---
name: authentication-design
group: web-development-ui-ux
description: "Design login, sessions, tokens, OAuth2/OIDC, MFA and password reset flows for web apps with secure defaults. Use when adding or reviewing sign-in, session or account recovery."
keywords_th: ["ระบบล็อกอิน", "ออกแบบ authentication", "jwt session", "oauth login", "สองขั้นตอน mfa", "รีเซ็ตรหัสผ่าน", "sso"]
keywords_en: ["login flow", "jwt vs session", "oauth2 pkce", "oidc", "mfa totp webauthn", "password reset", "session management"]
related: ["identity-access-management", "access-control-design", "web-security", "secrets-management"]
---
# authentication-design

## When to use
- Adding sign-in, registration or SSO to a web app.
- Choosing between server sessions and JWTs, or designing token refresh.
- Reviewing password reset, MFA enrollment or logout behavior.

## When NOT to use
- Role and permission rules after login: use `access-control-design`.
- Managing enterprise directories: use `identity-access-management`.

## Procedure
1. Decide the model: server-side session with opaque ID (simplest, revocable) versus short-lived access token plus rotating refresh token; justify against revocation needs.
2. Prefer a vetted provider or library; for third-party login use OAuth2 authorization code flow with PKCE and OIDC, validating `state`, `nonce`, issuer and audience.
3. Passwords: hash with argon2id (or bcrypt/scrypt if required), unique salt, no truncation, length-based rules per NIST SP 800-63B, check against breached lists.
4. Session cookie: `HttpOnly`, `Secure`, `SameSite`; regenerate the session ID on login and privilege change; set idle and absolute timeouts.
5. Rate-limit and lock out by account and IP; return identical messages for unknown user and wrong password to prevent enumeration.
6. Reset flow: single-use, expiring, hashed tokens; invalidate other sessions after a change.
7. MFA: TOTP or WebAuthn, with hashed recovery codes.
8. Log auth events without recording passwords or tokens; map the design to OWASP ASVS chapters.

## Output
Authentication design document: flow diagram, token and cookie settings table, threat notes and implementation tasks.

## Verify
- Session ID changes at login and the old one stops working after logout.
- Wrong-user and wrong-password responses are indistinguishable in body and timing.
- No secret, token or password appears in logs, URLs or client storage.
