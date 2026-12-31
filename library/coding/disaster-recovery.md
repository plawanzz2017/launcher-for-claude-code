---
name: disaster-recovery
group: cybersecurity-it-infrastructure
description: "Build or review a disaster recovery plan: RTO/RPO tiers, DR patterns, recovery order, runbooks and failover tests per NIST SP 800-34. Use for IT outage and site-loss recovery."
keywords_th: ["แผนกู้คืนระบบหลังภัยพิบัติ", "DR plan", "กู้คืนระบบ", "ระบบล่ม", "RTO RPO", "ไซต์สำรอง", "ทดสอบ failover", "ลำดับการกู้คืน"]
keywords_en: ["RTO", "RPO", "pilot light", "warm standby", "failover test", "runbook", "NIST SP 800-34", "recovery order"]
related: ["backup-strategy", "business-continuity", "database-replication", "incident-response"]
---
# disaster-recovery

## When to use
- A critical application has no documented way to recover if its data center or cloud region is lost.
- Leadership asks whether the stated RTO and RPO are actually achievable with current infrastructure.
- A DR test failed or has never been run, and the runbook must be rebuilt.

## When NOT to use
- Designing only the backup schedule and retention: use `backup-strategy`.
- Defining business impact and continuity of non-IT processes: use `business-continuity`.

## Procedure
1. Confirm scope, authorization and who may trigger a failover; DR tests on production need explicit approval.
2. Take RTO and RPO per service from the business impact analysis, and group services into tiers.
3. Map dependencies (DNS, identity, network, database, secrets, licensing) and derive the recovery order; identity and DNS usually come first.
4. Select a pattern per tier: backup and restore, pilot light, warm standby or active-active; compare cost against the RTO.
5. Compute achievable recovery time as the sum of detection, decision, provisioning, data restore and validation, and compare it with the RTO.
6. Write runbooks with exact commands, owners, contact tree, and the decision point for failback.
7. Plan tests: tabletop, then component failover in DEV, then a scheduled full exercise with measured times.

## Output
A DR plan with tier table (RTO, RPO, pattern, cost), dependency and recovery-order diagram, step-level runbooks, and a test schedule with success criteria.

## Verify
- Measured test times are at or below RTO, or the gap is recorded as a risk.
- Replication lag or last backup age is within RPO at test time.
- The runbook does not depend on systems that are themselves down in the scenario.
