---
name: incident-response
group: cybersecurity-it-infrastructure
description: "Run a security incident through triage, containment, eradication, recovery and lessons learned, with evidence handling. Use during a suspected breach, malware or account compromise on authorized systems."
keywords_th: ["รับมือเหตุการณ์ความปลอดภัย", "ถูกแฮก", "มัลแวร์", "จำกัดวงความเสียหาย", "เก็บหลักฐาน", "แผนตอบสนองเหตุ", "บัญชีถูกเจาะ"]
keywords_en: ["incident triage", "containment eradication recovery", "NIST SP 800-61", "forensic evidence", "ransomware response", "post-incident review", "IOC"]
related: ["security-log-analysis", "siem-analysis", "root-cause-analysis", "disaster-recovery"]
---
# incident-response

## When to use
- An alert or user report suggests a compromised account, workstation or server and you need a structured response.
- Ransomware or malware is found and you must decide what to isolate first and what evidence to keep.
- A past incident needs a post-incident report with root cause and corrective actions.

## When NOT to use
- Pure log hunting with no active incident: use `security-log-analysis`.
- Restoring services from backups after the incident is closed: use `disaster-recovery`.

## Procedure
1. Confirm who is the incident owner and what actions are authorized (isolate host, disable account, block IP). Record the decision-maker and time.
2. Triage: classify type and severity, list affected assets, data at risk, and any legal or notification duty (confirm with legal/DPO; do not assume deadlines).
3. Preserve evidence before changing anything: memory capture if feasible, disk image or snapshot, relevant logs, with SHA-256 hashes and a chain-of-custody note.
4. Contain with the least disruptive effective step: network isolation (VLAN or EDR isolate), account disable, credential reset, token revocation. Document each change and how to undo it.
5. Scope: pivot on indicators (IP, hash, account, persistence such as scheduled tasks, services, Run keys) across all hosts to find spread.
6. Eradicate: remove persistence, patch the entry vector, rotate every credential the attacker could have seen.
7. Recover: rebuild or restore from a known-good source, monitor closely, and verify before reconnecting.
8. Run a blameless review within an agreed window; map the attack to MITRE ATT&CK where evidence supports it.

## Output
An incident report: timeline (UTC), scope, evidence inventory with hashes, actions taken with rollback notes, root cause, indicators, and corrective action list with owners.

## Verify
- Every containment action has a timestamp, approver and reversal step.
- The scoping search covered all hosts sharing the indicators, not just the first one found.
- No compromised credential or persistence mechanism remains after eradication, confirmed by re-check.
