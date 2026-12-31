---
name: endpoint-security
group: cybersecurity-it-infrastructure
description: "Assess and harden workstations and laptops: EDR coverage, disk encryption, application control, local admin rights and baselines. Use for endpoint posture reviews or hardening plans."
keywords_th: ["ความปลอดภัยเครื่องลูกข่าย", "EDR", "แอนติไวรัส", "เข้ารหัสดิสก์", "ตั้งค่าความปลอดภัยคอมพิวเตอร์", "ควบคุมแอปพลิเคชัน", "สิทธิ์แอดมินในเครื่อง", "มัลแวร์"]
keywords_en: ["EDR coverage", "BitLocker", "application allowlisting", "LAPS", "CIS Benchmark", "attack surface reduction", "MITRE ATT&CK", "device compliance"]
related: ["server-hardening", "patch-management", "vulnerability-management", "incident-response"]
---
# endpoint-security

## When to use
- A fleet audit needs to show which devices lack EDR, disk encryption or current OS patches.
- Malware or ransomware hit a few laptops and you must tighten the baseline across the rest.
- You are writing an endpoint baseline (Windows, macOS, Linux) aligned to a CIS Benchmark.

## When NOT to use
- Hardening servers or server roles: use `server-hardening`.
- Investigating an active compromise: use `incident-response`.

## Procedure
1. Confirm authorization and the device scope (managed, BYOD, kiosks); do not touch unmanaged devices without approval.
2. Export the inventory from the MDM or EDR console and reconcile it with the asset register to find unmanaged or stale devices.
3. Measure coverage: EDR agent healthy, full-disk encryption on with recovery key escrowed, firewall on, OS build within the patch policy.
4. Check privilege: count local administrators per device, confirm unique local admin passwords (for example Windows LAPS), and review unquoted service paths.
5. Review application control (WDAC, AppLocker, or macOS equivalents) and attack surface reduction rules in audit mode before enforce mode.
6. Map gaps to MITRE ATT&CK techniques (credential dumping, persistence, defense evasion) to rank by risk.
7. Plan changes in pilot rings with a rollback for each policy and a helpdesk notice.

## Output
A findings report with coverage percentages by control, a risk-ranked gap list, a baseline policy set, and a ring-based rollout and rollback plan.

## Verify
- Device counts in the report match the asset register within a stated tolerance.
- Every enforce-mode policy was first run in audit mode with the results reviewed.
- No remediation step needs credentials stored in a script or ticket.
