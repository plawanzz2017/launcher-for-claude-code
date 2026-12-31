---
name: container-security
group: cybersecurity-it-infrastructure
description: "Assess and harden container images, runtimes and Kubernetes workloads: CVEs, privileges, capabilities, network policy and secrets. For authorized review of your own workloads."
keywords_th: ["ความปลอดภัยคอนเทนเนอร์", "สแกนช่องโหว่ image", "Docker รันด้วย root", "ตั้งค่า Kubernetes ปลอดภัย", "privileged container", "ตรวจ Dockerfile", "จำกัดสิทธิ์ pod"]
keywords_en: ["image vulnerability scan", "non-root user", "drop capabilities", "Pod Security Standards", "NetworkPolicy", "CIS Docker Benchmark", "docker socket mount"]
related: ["docker-containerization", "kubernetes-deployment", "vulnerability-management", "secrets-management"]
---
# container-security

## When to use
- A Dockerfile or Compose file is about to be deployed and needs a security review.
- A scanner reports many CVEs in an image and the real risk must be prioritized.
- A Kubernetes namespace needs least-privilege pod settings and network isolation.

## When NOT to use
- Building or optimizing images for function and size: use `docker-containerization`.
- Host operating system hardening: use `server-hardening`.

## Procedure
1. Confirm the workloads and registries in scope are yours or authorized; list base images and tags.
2. Review the Dockerfile: pinned base image (tag plus digest), minimal base, non-root USER, no secrets in layers or build args, multi-stage build.
3. Scan images with the approved scanner and triage by severity, exploitability and whether the vulnerable package is actually reachable; confirm which scanner the team uses.
4. Check runtime settings: no privileged mode, no host network or PID, no mounted Docker socket, capabilities dropped, read-only root filesystem, resource limits, seccomp profile.
5. For Kubernetes, check securityContext, Pod Security Standards level for the namespace, service-account token mounting, RBAC for wildcard verbs, and default-deny NetworkPolicy.
6. Confirm secrets come from a secret store or mounted secret, not image or environment files committed to git.
7. Map findings to the CIS benchmark items and propose fixes with a rollback (previous image digest).

## Output
A findings table (workload, issue, severity, evidence, fix, benchmark reference) plus a patched manifest or Dockerfile diff.

## Verify
- The fixed image still starts and passes its health check as a non-root user.
- A rescan shows the targeted CVEs gone, with the scan date and database version recorded.
- No secret value appears in the report, layers or manifests.
