---
name: infrastructure-as-code
group: cybersecurity-it-infrastructure
description: "Write, review and safely plan Terraform/Ansible-style infrastructure code, state and drift. Pick it for plan review, module design, remote state or reproducible environment changes."
keywords_th: ["โค้ดโครงสร้างพื้นฐาน", "Terraform plan", "drift ของระบบ", "state file", "Ansible playbook", "สร้างเซิร์ฟเวอร์อัตโนมัติ", "รีวิว IaC"]
keywords_en: ["terraform plan review", "state locking", "configuration drift", "ansible check mode", "tflint checkov", "module versioning", "remote backend", "immutable infrastructure"]
related: ["ci-cd-pipeline", "docker-containerization", "kubernetes-deployment", "cloud-security"]
defers_to: ["engineering-core"]
---
# infrastructure-as-code

## When to use
- Reviewing a Terraform or Ansible change before it is applied to an environment.
- Detecting and resolving drift between real resources and code.
- Structuring modules, environments and remote state for a new stack.

## When NOT to use
- Building the pipeline that runs these changes: use `ci-cd-pipeline`.
- Container image or cluster manifest work: use `kubernetes-deployment`.

## Procedure
1. Confirm the target environment, account and authorization; default to a non-production target first.
2. Run `terraform fmt -check`, `terraform validate`, and lint with tflint; scan with checkov or tfsec for open security groups, public storage and unencrypted volumes.
3. Pin provider and module versions; confirm remote state with locking and no local state committed.
4. Produce `terraform plan -out=tfplan` and read it line by line; flag every destroy or replace, especially stateful resources (databases, volumes).
5. Check that no secret appears in variables, outputs or state; use a secret store reference instead.
6. For drift use `terraform plan -refresh-only`; decide per resource whether code or reality is correct.
7. For Ansible use `--check --diff` first and confirm tasks are idempotent on a second run.
8. Apply only the saved plan after approval, with a rollback path (previous version tag, state backup).

## Output
A change review: plan summary (add/change/destroy counts), risk findings, required fixes, and an approved apply and rollback procedure.

## Verify
- A second plan after apply shows no changes.
- Destroy count in the plan matches what the change intended.
- Scanner results contain no new high findings and no secrets in state.

## Limits
Applying changes alters live infrastructure; require authorization and change approval. Deleting resources needs explicit owner sign-off.
