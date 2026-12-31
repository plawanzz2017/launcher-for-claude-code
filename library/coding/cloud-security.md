---
name: cloud-security
group: cybersecurity-it-infrastructure
description: "Review cloud accounts for misconfiguration: IAM, network exposure, storage, encryption keys and logging, against CIS Foundations benchmarks. Use for AWS, Azure or GCP posture reviews."
keywords_th: ["ความปลอดภัยคลาวด์", "ตรวจสอบ AWS", "ตรวจสอบ Azure", "ตั้งค่าคลาวด์ผิดพลาด", "สิทธิ์ IAM", "bucket สาธารณะ", "ประเมินความเสี่ยงคลาวด์"]
keywords_en: ["CSPM", "shared responsibility", "CIS Foundations Benchmark", "public bucket", "IAM least privilege", "CloudTrail", "security group exposure", "KMS key policy"]
related: ["identity-access-management", "infrastructure-as-code", "secrets-management", "container-security"]
---
# cloud-security

## When to use
- A new cloud account or subscription needs a baseline review before workloads go live.
- An audit asks for evidence of least privilege, encryption and logging in an existing environment.
- A public storage exposure or leaked access key was reported and the wider account must be checked.

## When NOT to use
- Reviewing Kubernetes images and runtime: use `container-security`.
- Writing the Terraform or other templates themselves: use `infrastructure-as-code`.

## Procedure
1. Confirm written authorization, the account or subscription IDs in scope, and that read-only audit roles are used.
2. Inventory identities: users, roles, service principals, access keys older than the rotation policy, and root or global admin usage with MFA status.
3. Analyze policies for wildcard actions and resources, and for cross-account trust that is too broad.
4. Check network exposure: security groups or NSGs open to 0.0.0.0/0 on admin ports, public IPs on databases, and public storage or snapshot sharing.
5. Check data protection: encryption at rest, key policies and rotation, TLS minimum versions.
6. Check logging: audit trail enabled in all regions, log integrity and immutable storage, and alerting on root or admin actions.
7. Rank findings by exploitability and blast radius, and propose fixes as code changes with a rollback.

## Output
A findings table (resource, benchmark control, severity, evidence, fix, rollback), an IAM exposure summary, and a prioritized remediation plan.

## Verify
- Each finding cites a resource ID and a reproducible read-only query.
- Fixes were not applied to production without separate approval.
- No access keys or secrets appear in the report or examples.
