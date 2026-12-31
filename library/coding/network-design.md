---
name: network-design
group: cybersecurity-it-infrastructure
description: "Design secure LAN/WAN/cloud networks: IP plan, VLAN segmentation, routing, redundancy and egress control. Use when planning a new network or re-segmenting an existing one for authorized environments."
keywords_th: ["ออกแบบเครือข่าย", "แบ่งเซกเมนต์เครือข่าย", "วางแผน IP", "VLAN", "ซับเน็ต", "เครือข่ายสำรอง", "DMZ"]
keywords_en: ["network segmentation", "VLSM subnetting", "VLAN design", "DMZ architecture", "high availability topology", "IP addressing plan", "network diagram"]
related: ["zero-trust-design", "network-troubleshooting", "firewall-policy-review", "network-analysis"]
defers_to: ["ports"]
---
# network-design

## When to use
- A new office, plant or data room needs an IP plan, VLAN layout and uplink design.
- A flat network must be segmented to isolate servers, guests, OT/IoT and management traffic.
- A design review is needed for redundancy, bandwidth oversubscription or a site-to-site VPN.

## When NOT to use
- Diagnosing a live outage or latency problem: use `network-troubleshooting`.
- Auditing an existing rule base on a firewall: use `firewall-policy-review`.

## Procedure
1. Gather requirements: sites, device counts per zone with growth margin, traffic flows, uptime target, compliance constraints, and existing address space to avoid overlap.
2. Build the IP plan with VLSM from a documented private range (RFC 1918). Usable hosts = 2^(32-prefix) - 2; size each subnet for growth and keep summarizable blocks per site.
3. Define zones and VLANs: users, servers, DMZ, management, guest, OT/IoT, with a purpose and owner for each. Put management on its own isolated VLAN.
4. Specify inter-zone policy as a flow matrix (source zone, destination zone, service, direction), default deny, enforced at a firewall or L3 ACL. Hand port allocations for internal apps to the port registry process.
5. Choose routing and redundancy: first-hop redundancy, link aggregation, dual uplinks, and spanning-tree protections (root placement, BPDU guard). Name the protocol only after confirming vendor support.
6. Check capacity: aggregate access bandwidth divided by uplink bandwidth gives the oversubscription ratio; compare with peak traffic.
7. Plan egress, DNS, NTP, logging and monitoring placement; remote access via VPN with MFA.
8. Write the cutover plan with maintenance window, pre-change config backups and a rollback step per stage.

## Output
A network design document with diagram saved under `docs\`, IP/VLAN table, zone flow matrix, redundancy description and cutover/rollback plan.

## Verify
- No subnets overlap and each fits its host count plus growth.
- Every required flow appears in the matrix and nothing is allowed that no requirement needs.
- A single link or device failure in the diagram does not cut a critical service.
