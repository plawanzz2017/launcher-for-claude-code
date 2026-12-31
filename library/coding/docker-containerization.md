---
name: docker-containerization
group: programming-software-engineering
description: "Write and optimize Dockerfiles and Compose files: multi-stage builds, small pinned images, non-root users, healthchecks. Use when containerizing an app or shrinking or hardening an image."
keywords_th: ["เขียน Dockerfile", "docker compose", "ลดขนาด image", "container รันไม่ขึ้น", "multi-stage build", "ทำแอปเป็น container"]
keywords_en: ["Dockerfile", "multi-stage build", "docker compose", "image size", "dockerignore", "non-root container", "healthcheck"]
related: ["kubernetes-deployment", "container-security", "ci-cd-pipeline", "infrastructure-as-code"]
defers_to: ["ports"]
---
# docker-containerization

## When to use
- Containerizing an application that currently runs only on a host.
- Reducing a multi-gigabyte image or a build that reinstalls dependencies on every change.
- Writing a Compose file for an app, its database and a local dev loop.

## When NOT to use
- Running the workload on a cluster with probes, rollouts and scaling: use `kubernetes-deployment`.
- Scanning and hardening images against vulnerabilities in depth: use `container-security`.

## Procedure
1. Identify runtime, entrypoint, build-time vs run-time dependencies, and listening port. Take the host port from the machine's port registry; do not copy a framework default.
2. Choose a base image and pin it by version tag, ideally with digest; prefer a slim or distroless runtime image where the app allows.
3. Use a multi-stage build: compile in a builder stage, copy only artifacts to the runtime stage.
4. Order layers for caching: copy manifests and lockfile, install dependencies, then copy source. Add a .dockerignore (.git, node_modules, build output, env files).
5. Run as a non-root USER, add a HEALTHCHECK, set an explicit CMD/ENTRYPOINT in exec form so signals reach the process.
6. Keep secrets out of ARG, ENV and layers; use runtime injection or BuildKit secret mounts. Verify with docker history.
7. Build, run, hit the health endpoint, then compare image size and rebuild time before and after.

## Output
- Dockerfile, .dockerignore and Compose file if needed.
- Build and run commands, port mapping and environment variable names (no values).
- Before/after image size and rebuild time.

## Verify
- docker run --rm with the image starts, passes the healthcheck and exits cleanly on SIGTERM.
- docker history and the filesystem contain no secrets, source control data or build tools in the runtime stage.
- The container process runs as a non-root user (check id inside the container).
