---
name: network-troubleshooting
group: cybersecurity-it-infrastructure
description: "Isolate connectivity, DNS, routing, MTU and latency faults layer by layer with captured evidence. Pick it when a link, VLAN or service is unreachable or slow on an authorized network."
keywords_th: ["เน็ตหลุด", "เครือข่ายช้า", "ping ไม่ผ่าน", "DNS ไม่ resolve", "แก้ปัญหาเครือข่าย", "IP ซ้ำ", "เชื่อมต่อพอร์ตไม่ได้"]
keywords_en: ["packet loss", "traceroute", "DNS resolution failure", "MTU mismatch", "duplicate IP", "port unreachable", "latency spike", "VLAN misconfiguration"]
related: ["network-design", "infrastructure-monitoring", "firewall-policy-review", "incident-response"]
defers_to: ["diagnose"]
---
# network-troubleshooting

## When to use
- A host or service is unreachable and you must find which layer fails.
- Users report intermittent slowness, drops or timeouts between two segments.
- Name resolution works from one subnet but not another.

## When NOT to use
- Designing a new topology or addressing plan: use `network-design`.
- Reviewing whether firewall rules are too permissive: use `firewall-policy-review`.

## Procedure
1. Confirm authorization, the affected source and destination, start time and what changed recently.
2. Reproduce from the failing client and from a known-good client; note the difference.
3. Layer 1-2: link state, speed/duplex, interface error and CRC counters, `arp -a` for duplicate IP or MAC flapping, VLAN and trunk membership.
4. Layer 3: `ping`, `tracert` or `pathping`, route table, default gateway, subnet mask; look for asymmetric routing.
5. MTU: `ping -f -l 1472` on Windows (`-M do -s 1472` on Linux) and lower until it passes.
6. DNS: `Resolve-DnsName` or `nslookup` against each configured server; compare answers and TTL.
7. Layer 4: `Test-NetConnection host -Port N`, `netstat -ano` for listeners; capture with tcpdump or Wireshark only on authorized segments, filtered by host.
8. Change one variable at a time and record the result of each test.

## Output
An evidence log (command, output, time), the identified fault layer and root cause, a fix proposal with risk, and a rollback plan.

## Verify
- The original failing test now passes from the original client.
- A control test on a neighboring host still works, so nothing else regressed.
- Results hold on repeat runs, not a single sample.

## Limits
Packet capture can expose user data; capture only what is authorized. Device config changes need change approval and a tested rollback.
