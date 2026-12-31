---
name: siem-analysis
group: cybersecurity-it-infrastructure
description: "Tune and use SIEM detections: check log source coverage, write correlation queries and Sigma rules, cut false positives. Use when reviewing alerts or building detections on an authorized SIEM platform."
keywords_th: ["ซีม", "กฎตรวจจับ", "แจ้งเตือนผิดพลาด", "ความครอบคลุมแหล่งล็อก", "คิวรีสืบสวน", "ปรับแต่งการแจ้งเตือน"]
keywords_en: ["SIEM use case", "Sigma rule", "correlation search", "false positive tuning", "log source coverage", "detection engineering", "SPL KQL query"]
related: ["security-log-analysis", "incident-response", "audit-logging", "anomaly-detection"]
---
# siem-analysis

## When to use
- A noisy alert fires hundreds of times a day and needs tuning without losing true positives.
- A new detection is needed for a technique (for example password spray or new admin group member) and must be written as a query or Sigma rule.
- You must assess which log sources are onboarded and which ATT&CK techniques are therefore blind spots.

## When NOT to use
- Manual review of raw log files outside a SIEM: use `security-log-analysis`.
- Handling a confirmed incident: use `incident-response`.

## Procedure
1. Confirm which SIEM platform and query language apply (Splunk SPL, Microsoft KQL, Elastic, other); do not assume. Confirm you have read-only or approved rule-edit access.
2. Inventory log sources and ingestion health: last event time per source, volume trend, parsing success rate, timestamp and timezone accuracy.
3. Map existing rules to MITRE ATT&CK techniques and list uncovered techniques relevant to the environment.
4. For a new detection, define the behavior, required fields, threshold and time window, and the benign cases to exclude (scanners, service accounts, jump hosts).
5. Write the query and, where portable, a Sigma rule; run it over a historical window to count hits.
6. Measure quality: alerts per day, true-positive ratio from a reviewed sample, precision = TP / (TP + FP). Quote the sample size.
7. Tune with allowlists scoped by host and account, not blanket suppression; add severity, owner and response runbook link.
8. Deploy in alert-only mode first, with change record and rollback (disable rule).

## Output
A detection pack: rule query or Sigma YAML, ATT&CK mapping, test results with hit counts, exclusion list with justification, and a coverage gap table.

## Verify
- The rule fires on a known-bad test event or replayed sample from an approved test.
- Exclusions do not hide the attacker case (check that the excluded account or host cannot be abused).
- Ingestion latency is lower than the rule's time window, so events are not missed.
