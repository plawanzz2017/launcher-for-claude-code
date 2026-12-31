---
name: backup-strategy
group: cybersecurity-it-infrastructure
description: "Design backup policy: 3-2-1-1-0, RPO-driven schedules, immutability, encryption, retention and restore testing. Use when defining or auditing how data is backed up and recovered."
keywords_th: ["กลยุทธ์สำรองข้อมูล", "แผนสำรองข้อมูล", "backup", "กู้คืนข้อมูล", "สำรองข้อมูลป้องกันแรนซัมแวร์", "นโยบายเก็บรักษาข้อมูล", "ทดสอบการกู้คืน"]
keywords_en: ["3-2-1-1-0", "RPO", "immutable backup", "retention policy", "restore test", "air gap", "backup encryption", "application-consistent"]
related: ["database-backup", "disaster-recovery", "database-restore", "business-continuity"]
---
# backup-strategy

## When to use
- A new system needs a backup design with schedule, retention and storage targets derived from its RPO.
- An audit or ransomware scare requires proving backups are immutable, separate from production credentials and restorable.
- Backup jobs succeed but nobody has ever tested a full restore.

## When NOT to use
- Backing up or restoring one specific database engine: use `database-backup`.
- Planning full-site failover and recovery order: use `disaster-recovery`.

## Procedure
1. Confirm scope and authorization; list systems, data stores, owners and data classification.
2. Get RPO per system from the business owner (confirm it; do not assume) and derive the maximum interval between recovery points.
3. Apply 3-2-1-1-0: three copies, two media types, one offsite, one immutable or offline, zero errors after verification.
4. Choose method per workload: application-consistent snapshots (for example VSS on Windows), database dumps or log shipping, file-level incrementals with periodic fulls. Estimate size and window: daily change rate x retention + full copies.
5. Protect the backups: encryption with keys stored separately, backup admin accounts isolated from the domain, immutability or object lock, and alerting on job deletion.
6. Set retention by legal and operational need; any pruning of old backups is deletion and needs explicit approval.
7. Schedule restore tests: file-level monthly, full-system at least quarterly, with measured restore time compared to the RTO.

## Output
A backup policy document: system matrix (RPO, method, schedule, target, retention), storage and capacity estimate, security controls, and a restore test calendar with pass criteria.

## Verify
- A real restore test was performed and its duration is recorded.
- Backup credentials cannot delete or modify the immutable copy.
- The schedule interval for each system is not greater than its RPO.
