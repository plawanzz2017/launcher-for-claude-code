---
name: firewall-policy-review
group: cybersecurity-it-infrastructure
description: "Audit firewall rule bases for any-any rules, shadowed or unused rules, excess exposure and missing documentation, then propose least-privilege fixes. Use for authorized rule reviews and change requests."
keywords_th: ["ตรวจสอบกฎไฟร์วอลล์", "กฎเปิดพอร์ต", "สิทธิ์ขั้นต่ำ", "กฎซ้ำซ้อน", "เปิดให้ทุกที่", "ทบทวนนโยบายไฟร์วอลล์", "Windows Firewall"]
keywords_en: ["firewall rule audit", "shadowed rules", "any-any rule", "rule hit count", "least privilege rules", "Get-NetFirewallRule", "change request review"]
related: ["network-design", "zero-trust-design", "server-hardening", "network-troubleshooting"]
defers_to: ["ports"]
---
# firewall-policy-review

## When to use
- A periodic rule-base review is due and the policy has grown with undocumented or duplicate rules.
- A change request asks to open a port and you must judge whether the scope is least-privilege.
- An audit finding cites any-any rules, open management interfaces or a disabled firewall profile.

## When NOT to use
- Designing the overall segmentation and addressing: use `network-design`.
- Hardening the OS beyond its firewall: use `server-hardening`.

## Procedure
1. Confirm authorization and get a read-only export (vendor config file, or on Windows `Get-NetFirewallRule` with `Get-NetFirewallPortFilter` and `Get-NetFirewallAddressFilter`). Do not edit live rules during review.
2. Parse rules into columns: order, name, action, direction, source, destination, service/port, profile, enabled, comment, owner, last hit count.
3. Flag risky rules: source or destination Any, port ranges instead of specific ports, allow rules for management or database ports from broad sources, services bound only to 127.0.0.1 that have a LAN rule, and any profile where the firewall is disabled.
4. Detect shadowed rules (an earlier rule fully covers a later one), redundant rules, contradictory rules and rules with zero hits over a stated period.
5. Compare against the approved flow matrix or application inventory; mark rules with no owner or business justification.
6. For each flagged rule propose a narrower replacement with a specific port and specific source subnet or IP. Ask for the source when it is unknown; never default to Any.
7. Order the changes: add the narrow rule, monitor, then disable (not delete) the old one. Include the exact export or command to restore it.

## Output
A findings table (rule ID, issue, risk, evidence, proposed replacement, owner, rollback) and a sorted change list.

## Verify
- Rule counts in the report match the export, including disabled rules.
- Each proposed narrower rule still covers the documented legitimate flow, confirmed with the owner or logs.
- Hit-count periods are long enough to include monthly or batch jobs before a rule is called unused.
