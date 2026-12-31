---
name: security-assessment
group: cybersecurity-it-infrastructure
description: "Run an authorized security assessment of a system or web app: scope, evidence, risk rating and remediation with rollback. Pick it for scoped review of exposure, not for unapproved testing."
keywords_th: ["ประเมินความปลอดภัย", "ตรวจช่องโหว่ระบบ", "ประเมินความเสี่ยงไซเบอร์", "รายงานผลตรวจความปลอดภัย", "ขอบเขตการทดสอบเจาะระบบ", "จัดอันดับความเสี่ยง", "แนวทางแก้ไขช่องโหว่", "ตรวจ config ความปลอดภัย"]
keywords_en: ["rules of engagement", "CVSS", "OWASP ASVS", "risk register", "attack surface", "remediation plan", "authorized scope", "evidence log"]
related: ["security-testing", "threat-modeling", "vulnerability-management", "firewall-policy-review"]
---
# security-assessment

## When to use
- An owner asks for a scoped security review of a server, network segment or web application they control.
- You must turn scanner output and configuration findings into a ranked, actionable risk report.
- Preparing evidence for an internal audit or customer questionnaire about security posture.

## When NOT to use
- Hands-on exploit-style testing against a defined target: use `security-testing`.
- Modeling threats at design time before anything is built: use `threat-modeling`.

## Procedure
1. Obtain written authorization: owner, in-scope hosts, URLs and accounts, excluded systems, test window, contact for incidents. If authorization is missing, stop and ask.
2. Inventory the attack surface: assets, exposed ports and services, user roles, data classes, and dependencies. Confirm anything unknown rather than assuming.
3. Choose the reference: OWASP ASVS or Top 10 for web apps, CIS Benchmarks for hosts, or the framework the client names. Confirm the version in use.
4. Collect evidence with non-destructive methods first: configuration review, headers and TLS checks, dependency audit, log review. Record command, time and output for each item.
5. Validate each finding to remove false positives; note preconditions and affected asset.
6. Rate risk as likelihood times impact, and add CVSS base score where a vulnerability identifier exists; record exploitability in this environment.
7. Write remediation per finding with effort, side effects and a rollback step; never apply changes to production without an approved change window.
8. Agree retest criteria and deadlines by severity.

## Output
- Assessment report: scope, method, findings table (ID, asset, evidence, rating, fix, rollback).
- Executive summary of top risks.
- Retest checklist.

## Verify
- Every tested target appears in the signed scope and nothing outside it was touched.
- Each finding has reproducible evidence and a confirmed affected version or setting.
- Recommended changes include a rollback and were checked for service impact.
