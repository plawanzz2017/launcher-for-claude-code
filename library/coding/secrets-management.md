---
name: secrets-management
group: cybersecurity-it-infrastructure
description: "Find, store, rotate and revoke secrets (API keys, passwords, tokens, certificates keys) across code, configs and CI. Use after a leak or when setting up a vault workflow."
keywords_th: ["จัดการ secret", "รหัสผ่านหลุดใน git", "หมุนเวียน API key", "เก็บ token อย่างปลอดภัย", "ตรวจหา credential ในโค้ด", "vault เก็บความลับ", "เพิกถอนคีย์"]
keywords_en: ["secret scanning", "key rotation", "credential leak", "vault", "environment variables", "git history leak", "short-lived tokens"]
related: ["certificate-management", "access-control-design", "authentication-design", "audit-logging"]
---
# secrets-management

## When to use
- A key or password was committed to a repository, pasted in chat, or printed in a log.
- A project stores credentials in .env files or CI variables and needs a proper secret store.
- A rotation schedule and ownership list for service credentials is required.

## When NOT to use
- TLS certificate lifecycle and expiry: use `certificate-management`.
- Designing user login flows: use `authentication-design`.

## Procedure
1. Confirm the repositories, systems and accounts in scope are authorized.
2. Inventory secrets: scan the working tree, full git history, CI configs, container layers and logs with a secret scanner; confirm which one the team uses. Record location and type only, never the value.
3. Treat any exposed secret as compromised: revoke or rotate at the provider first, then clean up.
4. Identify blast radius from the provider's audit logs: what the key could access and whether it was used from unknown addresses.
5. Move secrets to a managed store with per-service access, least privilege and short-lived credentials where supported; inject at runtime, not at build time.
6. Add prevention: pre-commit and CI scanning, .gitignore for env files, and masked variables in CI.
7. History rewriting or deleting files is destructive and shared; get explicit approval first and note that clones and caches may retain old copies.
8. Document owner, rotation interval, and the rotation procedure for each secret.

## Output
A secrets register (name, type, location, owner, rotation date, status) and an incident note for any exposure, with placeholders instead of real values.

## Verify
- The old credential is rejected by the provider after rotation.
- A rescan of tree, history and CI finds no remaining live secrets.
- The report and examples contain no real credential values.
