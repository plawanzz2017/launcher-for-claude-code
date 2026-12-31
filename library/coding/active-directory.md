---
name: active-directory
group: cybersecurity-it-infrastructure
description: "Review and operate Active Directory: replication health, FSMO roles, GPOs, privileged groups, stale accounts and Kerberos exposure. Authorized admin or audit work only."
keywords_th: ["ตรวจสอบ Active Directory", "Domain Controller", "นโยบาย GPO", "บัญชีผู้ใช้ค้างเก่า", "กลุ่ม Domain Admins", "replication ผิดพลาด", "ตรวจสิทธิ์โดเมน"]
keywords_en: ["dcdiag repadmin", "FSMO roles", "Group Policy audit", "privileged groups", "stale accounts", "Kerberos SPN", "tiered administration"]
related: ["identity-access-management", "access-control-design", "windows-server-admin", "security-assessment"]
---
# active-directory

## When to use
- Domain controllers show replication errors or logon failures across sites.
- An audit asks who holds Domain Admins, Enterprise Admins or other privileged rights.
- GPO changes or a cleanup of stale users and computers must be planned safely.

## When NOT to use
- Cloud or non-AD identity design: use `identity-access-management`.
- Attack simulation without written authorization: out of scope for this skill; use `security-assessment` only with a signed scope.

## Procedure
1. Confirm written authorization, the forest and domain names in scope, and the account type to be used (read-only where possible).
2. Check health: dcdiag, repadmin /replsummary and /showrepl, DNS records for each DC, time sync, and netdom query fsmo for role holders.
3. Enumerate privileged membership with Get-ADGroupMember (recursive) for Domain Admins, Enterprise Admins, Schema Admins and Administrators; flag service accounts and unexpected members.
4. Find stale objects: Get-ADUser and Get-ADComputer filtered by LastLogonTimestamp (accurate only to about 14 days) and PasswordLastSet; list, do not disable, until the owner confirms.
5. Review accounts with SPNs, never-expiring passwords, or delegation settings, as these raise Kerberos risk.
6. Export GPOs with Get-GPOReport; check links, security filtering, and result sets with gpresult on a sample client.
7. Propose changes in order of risk with a rollback (GPO backup via Backup-GPO, AD Recycle Bin status).

## Output
An AD assessment: health table, privileged-access list, stale-object candidates, GPO findings, and a change plan with rollback.

## Verify
- repadmin shows zero failures after any fix, not only a clean dcdiag.
- Stale-account lists use a documented threshold and were not actioned without owner confirmation.
- Every change names an approver and a tested restore path.
