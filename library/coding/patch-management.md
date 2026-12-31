---
name: patch-management
group: cybersecurity-it-infrastructure
description: "Plan and run OS and software patching: asset inventory, CVSS/EPSS/KEV prioritization, test rings, maintenance windows and rollback. Use for patch policy, backlogs or emergency CVEs."
keywords_th: ["จัดการแพตช์", "อัปเดตความปลอดภัย", "แพตช์ช่องโหว่", "ช่วงเวลาบำรุงรักษา", "WSUS", "ลำดับความสำคัญช่องโหว่", "แพตช์ฉุกเฉิน"]
keywords_en: ["CVSS", "EPSS", "CISA KEV", "patch rings", "maintenance window", "WSUS", "patch compliance", "emergency patch"]
related: ["vulnerability-management", "release-management", "it-asset-management", "server-hardening"]
---
# patch-management

## When to use
- A critical CVE is announced and you must decide what to patch first and by when.
- The patch backlog grew and compliance reporting needs a clear SLA by severity.
- You are designing rings (pilot, broad, critical servers) and maintenance windows for a mixed fleet.

## When NOT to use
- Running vulnerability scans and triaging findings broadly: use `vulnerability-management`.
- Deploying your own application build: use `release-management`.

## Procedure
1. Confirm authorization, scope and change-management rules; check that no change freeze applies.
2. Build the inventory of OS builds, firmware and third-party software from the asset register and agent data; list unmanaged assets separately.
3. Prioritize each CVE using CVSS base score, EPSS probability, presence in the CISA Known Exploited Vulnerabilities catalog, and asset exposure and criticality. Confirm the organization's own SLA targets rather than assuming them.
4. Check vendor advisories for known regressions, reboot requirements and dependencies (database, cluster, driver).
5. Test in a pilot ring that mirrors production; record a pre-patch snapshot or backup and verify it is restorable.
6. Roll out in rings with health checks between them, and a stop condition (error rate or failed services).
7. Define rollback per patch type (uninstall KB, package downgrade, snapshot revert) and where none exists, state the compensating control.

## Output
A patch plan with prioritized CVE table, ring schedule, window calendar, rollback steps and a compliance report (patched, pending, exempt with reason).

## Verify
- Post-patch scans or version queries confirm the fix, not just the deployment status.
- Every exempt asset has a compensating control and an expiry date.
- A tested rollback exists before the first production ring.
