---
name: ci-cd-pipeline
group: programming-software-engineering
description: "Design, fix and harden CI/CD pipelines: stages, caching, artifacts, secrets and promotion gates. Use for slow or flaky builds, new pipelines, or automating deploys."
keywords_th: ["pipeline CI/CD", "build ช้า", "deploy อัตโนมัติ", "GitHub Actions", "test พังบ้างไม่พังบ้าง", "ซ่อน secret ใน pipeline"]
keywords_en: ["GitHub Actions", "GitLab CI", "build cache", "artifact promotion", "flaky tests", "pipeline as code", "OIDC deploy"]
related: ["release-management", "docker-containerization", "test-automation", "infrastructure-as-code"]
---
# ci-cd-pipeline

## When to use
- Creating a pipeline for a repo that currently builds and deploys by hand.
- Cutting a 20-minute build, or fixing intermittent red builds caused by flaky tests or stale caches.
- Adding a manual approval gate and secret handling between DEV and production.

## When NOT to use
- Deciding whether a build may go to production: use `release-validation`.
- Writing the Dockerfile the pipeline builds: use `docker-containerization`.

## Procedure
1. Read the existing config (.github/workflows, .gitlab-ci.yml, Jenkinsfile, azure-pipelines.yml) and list current stages, triggers and runtime per job.
2. Order stages fail-fast: lint and type check, unit tests, build, integration tests, package, deploy. Run independent jobs in parallel.
3. Cache dependencies keyed on the lockfile hash; build artifacts once and promote the same artifact through environments instead of rebuilding.
4. Pin third-party actions or images to a version or commit SHA; set job timeouts and concurrency groups to cancel superseded runs.
5. Store secrets only in the CI secret store, scope tokens to least privilege, prefer short-lived OIDC credentials, and confirm no step echoes them. Be careful with triggers that run untrusted fork code with secrets.
6. Deploy to DEV automatically; require a manual approval step before production.
7. Lint the config with the platform's validator (confirm which exists) and run it on a branch before merging.

## Output
- Pipeline config file(s) with stage diagram in text.
- Table of jobs: trigger, duration before/after, cache key, artifacts.
- Rollback procedure and secret inventory (names only, no values).

## Verify
- A cold run and a warm run both pass, and the warm run is measurably faster over several runs.
- Logs from a deliberately failing run contain no secret values.
- The production job cannot start without the approval step and uses the artifact from the tested build.
