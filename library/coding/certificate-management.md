---
name: certificate-management
group: cybersecurity-it-infrastructure
description: "Inventory, renew, rotate and audit TLS/X.509 certificates and their chains. Pick it for expiry risks, chain or SAN errors, ACME renewal, or key rotation on authorized systems."
keywords_th: ["ใบรับรองหมดอายุ", "ต่ออายุ SSL", "จัดการ certificate", "TLS chain ผิด", "CSR", "ติดตั้งใบรับรอง", "หมุนเวียนกุญแจ"]
keywords_en: ["TLS certificate expiry", "X.509 chain", "ACME renewal", "CSR generation", "key rotation", "SAN mismatch", "PKCS#12 conversion", "OCSP stapling"]
related: ["secrets-management", "web-security", "server-hardening", "authentication-design"]
---
# certificate-management

## When to use
- A production endpoint has a certificate expiring within 30 days, or users see a chain or name-mismatch warning.
- You need an inventory of all certificates across servers, load balancers and internal CAs, with owners and expiry dates.
- You are moving to automated issuance (ACME, RFC 8555) or rotating keys after a suspected exposure.

## When NOT to use
- Storing or rotating passwords, API tokens and vault entries: use `secrets-management`.
- Hardening the OS or web server beyond TLS settings: use `server-hardening`.

## Procedure
1. Confirm written authorization and the list of hosts in scope, including the owner of each service.
2. Inspect each endpoint: `openssl s_client -connect host:443 -servername host` piped to `openssl x509 -noout -subject -issuer -dates -ext subjectAltName`.
3. Record days to expiry, SAN list, key type and size (RSA at least 2048 or ECDSA P-256), signature algorithm (SHA-256 or better), EKU and key usage.
4. Verify the full chain is served in order (leaf, intermediate) and that the root is not bundled needlessly.
5. Generate the CSR with a fresh private key kept on the target host; confirm the cert matches the key by comparing public key hashes.
6. Stage the new cert beside the old one, validate config (`nginx -t` or equivalent), then reload rather than restart.
7. Keep the previous cert and key until the owner signs off; retiring them needs explicit approval.
8. Set renewal automation and an alert at 30, 14 and 7 days.

## Output
A certificate inventory table (host, subject, SAN, issuer, expiry, key, owner), a findings list ranked by risk, and a change plan with rollback steps.

## Verify
- Re-run the s_client check and confirm the new serial, dates and a clean chain.
- Test from a client with a clean trust store, and test every SAN name.
- Confirm the private key never left the host and no key appears in tickets or logs.

## Limits
Only act on systems you are authorized to change. Public CA issuance and compliance attestations (PCI DSS, etc.) need the responsible security owner.
