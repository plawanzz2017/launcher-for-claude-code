---
name: it-asset-management
group: cybersecurity-it-infrastructure
description: "Build and reconcile an IT asset register across hardware, software and licenses with lifecycle and ownership. Pick it for audits, CMDB cleanup, EOL tracking or license compliance."
keywords_th: ["ทะเบียนทรัพย์สินไอที", "CMDB", "ตรวจนับอุปกรณ์", "license ซอฟต์แวร์", "อุปกรณ์หมดประกัน", "วงจรชีวิตอุปกรณ์", "ทรัพย์สินไม่มีเจ้าของ"]
keywords_en: ["CMDB reconciliation", "asset inventory", "license compliance", "end of life tracking", "ghost assets", "warranty expiry", "ISO 19770", "software entitlement"]
related: ["patch-management", "vulnerability-management", "infrastructure-monitoring", "backup-strategy"]
---
# it-asset-management

## When to use
- Discovery scans, procurement records and the CMDB disagree on what devices exist.
- Preparing for a software license audit or vendor true-up.
- Finding unmanaged, unowned or end-of-life devices before a security review.

## When NOT to use
- Deciding which patches to apply and when: use `patch-management`.
- Scoring and prioritizing CVEs on those assets: use `vulnerability-management`.

## Procedure
1. Confirm scope and authorization, and agree the required fields: asset tag, serial, model, owner, location, status, purchase date, warranty end, EOL date, cost center.
2. Export from each source: network discovery, AD/MDM or endpoint agent, procurement/finance, and the current CMDB.
3. Normalize keys (serial uppercased, MAC without separators, hostname lowercase) and match on serial first, then MAC, then hostname.
4. Classify mismatches: in discovery but not in register (shadow), in register but unseen for 90 days (possible ghost), duplicates, missing owner.
5. For software, compare installed counts against entitlements per product and metric (per user, per core, per device) and compute the over/under position.
6. Flag assets past vendor EOL or warranty and assets with status inconsistent with last-seen date.
7. Propose lifecycle state changes (in stock, deployed, retired); never mark disposal or wipe without the owner's written approval.

## Output
A reconciled asset register, an exceptions list with counts by category, a license position table, and an owner-confirmation worklist.

## Verify
- Register count equals the sum of matched, shadow and ghost groups with no unaccounted rows.
- A random sample of 20 assets traces to a physical or agent-confirmed record.
- No duplicate serials remain.

## Limits
License interpretation depends on vendor contracts; legal or procurement staff must confirm compliance conclusions.
