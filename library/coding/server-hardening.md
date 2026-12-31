---
name: server-hardening
group: cybersecurity-it-infrastructure
description: "Harden Linux and Windows servers against CIS Benchmarks or DISA STIG: services, SSH/RDP, accounts, auditing and exposed ports. Use before go-live or after an audit finding."
keywords_th: ["เสริมความแข็งแกร่งเซิร์ฟเวอร์", "hardening", "ตั้งค่าความปลอดภัยเซิร์ฟเวอร์", "ปิดพอร์ตที่ไม่จำเป็น", "ตั้งค่า SSH", "CIS Benchmark", "ตรวจสอบเซิร์ฟเวอร์ก่อนใช้งานจริง"]
keywords_en: ["CIS Benchmark", "DISA STIG", "sshd_config", "auditd", "security baseline", "OpenSCAP", "Lynis", "attack surface reduction"]
related: ["linux-server-admin", "windows-server-admin", "patch-management", "firewall-policy-review"]
defers_to: ["ports"]
---
# server-hardening

## When to use
- A new server image must meet a baseline before it is promoted from DEV.
- A vulnerability scan or audit flagged weak SSH, SMB, TLS or service settings.
- You need a repeatable hardening standard for a mixed Linux and Windows estate.

## When NOT to use
- Rolling out OS updates only: use `patch-management`.
- Reviewing perimeter firewall rules: use `firewall-policy-review`.

## Procedure
1. Confirm authorization and the target list; work on a snapshot or DEV clone first and record the current configuration.
2. Choose the benchmark and profile (CIS Level 1 or 2, or DISA STIG) matching the OS version, and confirm the exact version with the team.
3. Run a read-only scan (for example OpenSCAP, Lynis or a CIS assessor) and record the baseline score.
4. Reduce attack surface: list listening sockets (ss -tulpn or Get-NetTCPConnection), disable unused services, and require each remaining port to have a specific source restriction.
5. Harden access: key-only SSH, PermitRootLogin no, account lockout, password policy, NLA for RDP, and remove unused local accounts.
6. Enable auditing (auditd or Windows advanced audit policy), time sync, and log forwarding.
7. Apply changes in small batches with a rollback script per batch, and test application function after each one.

## Output
A hardening report with before and after scan scores, a control-by-control table (applied, exception, reason), and the change and rollback scripts.

## Verify
- The re-scan score improved and every exception has an owner and a reason.
- The service still passes its functional smoke test after hardening.
- A second admin path (console or out-of-band) was confirmed before changing SSH or RDP.
