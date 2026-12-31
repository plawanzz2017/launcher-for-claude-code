---
name: windows-server-admin
group: cybersecurity-it-infrastructure
description: "Administer, troubleshoot and harden Windows Server roles, services, updates, event logs and firewall with PowerShell. Use for server faults, baseline reviews and role changes."
keywords_th: ["ดูแล Windows Server", "แก้ปัญหา Windows Server", "PowerShell เซิร์ฟเวอร์", "อัปเดตแพตช์ Windows", "Event Viewer", "ตั้งค่า Remote Desktop", "บริการหยุดทำงาน"]
keywords_en: ["PowerShell remoting", "Windows roles and features", "event log analysis", "WSUS", "RDP NLA", "service recovery", "Windows Firewall rule"]
related: ["server-hardening", "patch-management", "active-directory", "firewall-policy-review"]
defers_to: ["ports"]
---
# windows-server-admin

## When to use
- A Windows service keeps stopping or a role (IIS, DNS, file services) misbehaves after an update.
- A server must be reviewed against a hardening baseline before going live.
- A change such as adding a role or opening an inbound firewall rule needs a safe plan.

## When NOT to use
- Domain-wide identity, GPO or replication issues: use `active-directory`.
- Broad hardening checklist across operating systems: use `server-hardening`.

## Procedure
1. Confirm authorization, the target hosts, and the change window; take a snapshot or backup reference before any change.
2. Collect facts: Get-ComputerInfo, Get-HotFix, Get-WindowsFeature, Get-Service, and Get-NetTCPConnection for listening ports.
3. Read evidence in Event Viewer or Get-WinEvent (System, Application, Security) around the incident time; note event IDs and sources.
4. Check disk, memory and pending reboot state before diagnosing application faults.
5. Review exposure: RDP with Network Level Authentication, SMBv1 disabled, local administrators group membership, and local firewall profiles enabled.
6. For inbound firewall rules, require a specific port and a specific remote address; never use Any, and never disable the firewall, even for testing.
7. Apply the smallest change, log it, and record the exact revert command.
8. Re-test the service and confirm that the event log no longer shows the original error.

## Output
A findings and action report: host facts, evidence with event IDs, risk-ranked fixes with commands, and a rollback step for each change.

## Verify
- Every proposed command was read-only unless a change window and approval were recorded.
- Each new firewall rule has an explicit port and source scope.
- The original symptom is re-tested after the change, not assumed fixed.
