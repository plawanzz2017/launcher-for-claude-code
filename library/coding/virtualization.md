---
name: virtualization
group: cybersecurity-it-infrastructure
description: "Plan, troubleshoot and review virtualization hosts and VMs (Hyper-V, VMware, KVM): sizing, overcommit, storage latency, snapshots, HA and live migration."
keywords_th: ["เซิร์ฟเวอร์เสมือน", "VM ช้า", "Hyper-V", "VMware ESXi", "snapshot ค้าง", "ย้าย VM", "จัดสรร vCPU"]
keywords_en: ["hypervisor", "vCPU overcommit", "CPU ready", "datastore latency", "live migration", "VM snapshot chain", "high availability cluster"]
related: ["capacity-planning", "backup-strategy", "disaster-recovery", "infrastructure-as-code"]
---
# virtualization

## When to use
- VMs feel slow and the cause may be CPU contention, memory pressure or storage latency.
- A host or cluster is being sized, patched or migrated and needs a safe plan.
- Old snapshots or sprawling VMs need review before they cause outages.

## When NOT to use
- Container workloads and images: use `container-security` or `docker-containerization`.
- Long-range growth forecasting: use `capacity-planning`.

## Procedure
1. Confirm authorization, the platform and version, and the maintenance window; identify which tool is available for management and confirm access.
2. Inventory hosts, VMs, vCPU and RAM assigned, disks, and snapshots (age and chain depth).
3. Compute the overcommit ratio = total vCPU / physical cores (threads counted separately); compare with the platform vendor's guidance, which must be confirmed.
4. Check contention metrics: CPU ready or wait, memory ballooning or swapping, and datastore read and write latency; compare against baseline.
5. Review snapshots: flag chains that are long or older than policy; consolidate only after confirming a recent backup.
6. Verify HA design: failover capacity with one host down (N+1), shared storage paths, network redundancy, and live migration compatibility.
7. Plan changes in order, with a rollback (snapshot or backup restore point, original configuration export).

## Output
A virtualization review: inventory table, contention findings with metrics, right-sizing and snapshot actions, HA gaps, and a change plan with rollback.

## Verify
- Metrics cover the incident window and peak hours, not only a quiet sample.
- A tested backup exists before any snapshot consolidation, migration or resize.
- Post-change latency and contention numbers improved versus the baseline.
