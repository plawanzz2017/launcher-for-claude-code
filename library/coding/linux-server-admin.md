---
name: linux-server-admin
group: cybersecurity-it-infrastructure
description: "Administer, troubleshoot and secure Linux servers: systemd services, journald logs, disk, SSH, users and firewall. Use for service faults, access setup and routine operations."
keywords_th: ["ดูแล Linux เซิร์ฟเวอร์", "แก้ปัญหา Linux", "systemd service", "ตั้งค่า SSH", "ดิสก์เต็ม", "จัดการผู้ใช้ Linux", "ตั้งค่า firewall Linux"]
keywords_en: ["systemctl", "journalctl", "sshd_config", "sudoers", "df inode", "nftables ufw", "cron timer"]
related: ["server-hardening", "patch-management", "infrastructure-monitoring", "docker-containerization"]
defers_to: ["ports"]
---
# linux-server-admin

## When to use
- A systemd unit fails to start or restarts in a loop.
- A disk reports full or a process is out of memory and the cause is unclear.
- SSH access, sudo rights or firewall rules need to be set up or tightened.

## When NOT to use
- Container image or runtime risk: use `container-security`.
- Fleet patch scheduling and compliance tracking: use `patch-management`.

## Procedure
1. Confirm authorization, the host, and distribution and version (cat /etc/os-release); note whether a snapshot or backup exists.
2. Inspect state read-only first: systemctl status, journalctl -u <unit> --since, dmesg, ss -tlnp for listeners, and uptime for load.
3. For space issues check both df -h and df -i (inodes), then du on the largest mount; look for deleted-but-open files with lsof.
4. For SSH, review sshd_config (key authentication, root login, allowed users); validate with sshd -t before reloading, and keep a second session open.
5. Edit sudoers only with visudo; prefer group-based, least-privilege rules.
6. Firewall rules need a specific port and source address; do not open to any source or disable the firewall.
7. Back up each file before editing, apply the change, then reload rather than restart where possible.
8. Record the change and the revert command.

## Output
A runbook-style report: observed evidence (command and key output), root cause, changes applied or proposed, and revert steps.

## Verify
- The sshd -t or unit-file syntax check passed before any reload.
- The service status and a functional test pass after the change, and a new login works before the old session is closed.
- No destructive command (rm, mkfs, disk wipe) was run without explicit approval.
