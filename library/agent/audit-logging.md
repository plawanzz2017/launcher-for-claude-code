---
name: audit-logging
group: ai-governance-enterprise-security
description: "Design tamper-evident audit logs for AI and enterprise systems: event catalog, fields, correlation IDs, PII minimization, retention, integrity. Use when you need traceable evidence of who did what."
keywords_th: ["บันทึก audit log", "ออกแบบ log การตรวจสอบ", "ร่องรอยการใช้งาน AI", "เก็บ log ตามกฎหมาย", "log ป้องกันการแก้ไข", "ตรวจสอบย้อนหลัง"]
keywords_en: ["audit trail", "tamper-evident logs", "log retention", "event schema", "correlation ID", "NIST AU controls"]
related: ["security-log-analysis", "ai-observability", "siem-analysis", "data-lineage"]
---
# audit-logging

## When to use
- Defining what an AI assistant must log (prompts, tool calls, approvals, data accessed) for later investigation.
- Preparing audit evidence for a compliance review of an enterprise AI deployment.
- Fixing logs that lack user identity, timestamps, or contain raw personal data.

## When NOT to use
- Analyzing existing logs for attacks: use `security-log-analysis`.
- Dashboards and tracing for model latency and quality: use `ai-observability`.

## Procedure
1. Confirm the drivers: internal policy, PDPA, the Thai Computer Crime Act, and any framework in scope. Have legal confirm the retention periods rather than assuming them.
2. Build an event catalog: authentication, authorization decisions (allow and deny), data access and export, configuration and permission changes, model or prompt changes, tool calls, human approvals, and errors.
3. Define a schema per event: UTC timestamp from a synced clock, actor (user or agent identity), action, resource, outcome, source address, correlation ID, and policy or model version. Cover the NIST SP 800-53 AU-2 and AU-3 content expectations if that framework is in use.
4. Minimize content: log hashes or references for prompts and responses, mask personal data, and never log secrets or tokens.
5. Protect integrity: append-only or WORM storage, a hash chain or signed batches, separate write and read roles, and restricted admin access (AU-9 intent).
6. Set retention, archival, and deletion rules per event class, and alert on log pipeline failure or gaps.
7. Write test scenarios that trigger each event and confirm it appears with every field populated.

## Output
An audit logging specification: event catalog, field schema, storage and integrity design, retention table, access policy, and a test evidence sheet.

## Verify
- Following one correlation ID reconstructs a full request from user to tool result.
- Altering or deleting a stored entry is detected by the integrity check.
- A grep of the logs for sample personal data and secrets returns nothing.
