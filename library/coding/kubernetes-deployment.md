---
name: kubernetes-deployment
group: programming-software-engineering
description: "Author and validate Kubernetes manifests or Helm charts: Deployments, probes, resources, rollouts, Services and rollback. Use when deploying an app to a cluster or debugging a failing rollout."
keywords_th: ["deploy บน Kubernetes", "เขียน manifest k8s", "pod ขึ้นไม่ได้", "CrashLoopBackOff", "rolling update", "Helm chart"]
keywords_en: ["Deployment manifest", "readiness probe", "CrashLoopBackOff", "rolling update", "HPA", "Helm chart", "kubectl rollout"]
related: ["docker-containerization", "infrastructure-as-code", "container-security", "ci-cd-pipeline"]
---
# kubernetes-deployment

## When to use
- Writing Deployment, Service, ConfigMap and Ingress manifests (or a Helm chart) for a containerized app.
- Diagnosing pods stuck in Pending, ImagePullBackOff or CrashLoopBackOff.
- Planning a zero-downtime rollout and a rollback path.

## When NOT to use
- Building the image itself: use `docker-containerization`.
- Provisioning the cluster or cloud network from code: use `infrastructure-as-code`.

## Procedure
1. Confirm the target first: kubectl config current-context and namespace. Do not apply to a context you did not verify.
2. Define the Deployment with a selector that exactly matches the pod template labels; reference an immutable image tag or digest, not latest.
3. Set resource requests and limits from measured usage; add startup, readiness and liveness probes pointing at real endpoints.
4. Set the RollingUpdate strategy (maxSurge, maxUnavailable) and add a PodDisruptionBudget; add an HPA only if metrics are available.
5. Expose with a Service whose targetPort matches containerPort; keep configuration in ConfigMap and sensitive values in Secret objects created outside the repo.
6. Apply a securityContext (runAsNonRoot, readOnlyRootFilesystem where possible, dropped capabilities) and a NetworkPolicy limiting ingress to known sources.
7. Validate with kubectl apply --dry-run=server and kubectl diff (or a schema validator such as kubeconform - confirm availability), apply to DEV, then watch kubectl rollout status.
8. For failures read kubectl describe pod, kubectl logs --previous and events before changing anything.

## Output
- Manifest or chart files with values per environment.
- Apply, status-check and rollback commands (kubectl rollout undo).
- Short note on resources, probes and rollout settings chosen and why.

## Verify
- Server-side dry run and diff show only intended changes.
- Rollout completes with all replicas Ready, and a deliberate bad image triggers a halted rollout, not an outage.
- The Service resolves to ready endpoints (kubectl get endpoints) and no secret values appear in the repo.
