---
name: security-log-analysis
group: cybersecurity-it-infrastructure
description: "Investigate Windows, Linux, firewall and application logs for suspicious activity: failed logons, privilege use, lateral movement. Use for authorized log review and building an event timeline."
keywords_th: ["วิเคราะห์ล็อก", "ล็อกความปลอดภัย", "ล็อกอินล้มเหลว", "ตรวจสอบเหตุการณ์ผิดปกติ", "Event Log", "ไทม์ไลน์เหตุการณ์", "ล็อกไฟร์วอลล์"]
keywords_en: ["Windows event IDs", "brute force detection", "auth.log", "timeline reconstruction", "log correlation", "failed logon 4625", "syslog review"]
related: ["siem-analysis", "incident-response", "audit-logging", "anomaly-detection"]
---
# security-log-analysis

## When to use
- Repeated failed logons are reported and you must decide whether it is a brute force, a password spray or a misconfigured service.
- A host is suspected compromised and you need a timeline from Windows Security, Sysmon, `/var/log/auth.log` or web server logs.
- Firewall deny/allow logs must be reviewed for scanning or data exfiltration patterns.

## When NOT to use
- Writing or tuning correlation rules inside a SIEM platform: use `siem-analysis`.
- Running containment and recovery once compromise is confirmed: use `incident-response`.

## Procedure
1. Confirm authorization and the log scope (hosts, date range, timezone). Work on copies; record file hashes (`Get-FileHash` or `sha256sum`) before analysis.
2. Check log integrity: gaps, clock skew between sources, and cleared logs (Windows event 1102 or 104).
3. Normalize timestamps to UTC and fields to a common schema (time, host, user, source IP, action, result).
4. Hunt by pattern. Windows: 4624 logon type (3 network, 10 remote interactive), 4625 failures with status/substatus, 4672 special privileges, 4688 process creation, 4720/4728/4732 account and group changes, 4768/4769 Kerberos tickets. Linux: sshd Failed/Accepted, sudo, su.
5. Quantify: failures per source IP and per account, distinct accounts per IP (spray signature), success after many failures.
6. Correlate across sources by user, IP and time window to build one ordered timeline.
7. Separate facts from hypotheses; mark each finding with the supporting log line reference.
8. Recommend next actions without changing the system; any containment needs owner approval.

## Output
An evidence-backed timeline table (UTC time, source, event, interpretation, confidence), a findings summary with indicators (IPs, accounts, hashes), and open questions.

## Verify
- Each finding cites an exact log file and line or event record ID.
- Time ordering holds after timezone and clock-skew correction.
- Benign explanations (scheduled tasks, vulnerability scanners, service accounts) were checked before labeling activity malicious.
