---
name: identity-access-management
group: cybersecurity-it-infrastructure
description: "Review and design identities, roles, MFA, privileged access and joiner-mover-leaver processes with least privilege. Use for access recertification, orphaned accounts and role cleanup on authorized directories."
keywords_th: ["จัดการสิทธิ์เข้าถึง", "ทบทวนสิทธิ์", "บัญชีผู้ใช้ค้างระบบ", "สิทธิ์ขั้นต่ำ", "ยืนยันตัวตนหลายปัจจัย", "บัญชีผู้ดูแลระบบ", "พนักงานลาออก"]
keywords_en: ["least privilege", "access recertification", "joiner mover leaver", "privileged access management", "segregation of duties", "orphaned accounts", "RBAC role mining"]
related: ["access-control-design", "authentication-design", "active-directory", "zero-trust-design"]
---
# identity-access-management

## When to use
- An access review is due and you must find stale, orphaned, over-privileged or shared accounts.
- A joiner-mover-leaver process needs design or audit because leavers keep access after departure.
- Admin rights and service accounts need restructuring toward least privilege and MFA.

## When NOT to use
- Designing the login flow, session or token handling of an application: use `authentication-design`.
- Day-to-day Active Directory troubleshooting or GPO work: use `active-directory`.

## Procedure
1. Confirm authorization, the identity sources in scope (Active Directory, Entra ID, SaaS, databases) and who owns each; use read-only queries first.
2. Export accounts with last logon, password age, enabled state, group memberships and manager/owner. Cross-check against the HR roster to find leavers and unowned accounts.
3. Classify accounts: human, privileged, service, shared, break-glass. Flag privileged group members (Domain Admins and equivalents) and service accounts with interactive logon or non-expiring passwords.
4. Test MFA coverage, especially for admin, remote access and email; list exceptions with reasons.
5. Check segregation of duties conflicts (for example requester and approver of payments) and nested or inherited group paths.
6. Compare entitlements to role baselines; recommend role-based groups instead of per-user grants.
7. Propose changes in order of risk: disable before delete, reduce privilege before removal. Record the previous state of each change for rollback.
8. Get owner sign-off per application on keep/revoke decisions.

## Output
An access review workbook (account, type, owner, last use, privilege level, MFA, finding, recommended action, approver) plus a summary of counts and a prioritized change plan with rollback notes.

## Verify
- Account totals reconcile between the directory export and the review workbook.
- Every disabled or revoked item has a named approver and a restore path.
- Group nesting was expanded, so no one retains admin rights through an indirect group.
