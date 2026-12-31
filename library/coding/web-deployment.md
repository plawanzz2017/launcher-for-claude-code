---
name: web-deployment
group: web-development-ui-ux
description: "Ship a web app to hosting with build config, environment variables, HTTPS, caching headers, health checks and rollback. Pick it when releasing a site or frontend to a server or CDN."
keywords_th: ["deploy เว็บไซต์", "ขึ้นเซิร์ฟเวอร์", "ตั้งค่า nginx", "ติดตั้ง SSL", "ตั้งค่า environment variable", "ย้อนกลับเวอร์ชัน", "build production", "ตั้งโดเมน"]
keywords_en: ["reverse proxy", "TLS certificate", "cache-control", "blue-green deploy", "health check", "CDN invalidation", "env variables", "rollback"]
related: ["ci-cd-pipeline", "docker-containerization", "release-management", "server-hardening"]
defers_to: ["ports"]
---
# web-deployment

## When to use
- Publishing a built SPA or server-rendered app to a VM, container host or CDN for the first time.
- Adding HTTPS, a custom domain, or a reverse proxy in front of an existing web app.
- Planning a zero-downtime update with a defined rollback path.

## When NOT to use
- Designing the build and test pipeline itself: use `ci-cd-pipeline`.
- Hardening the host operating system: use `server-hardening`.

## Procedure
1. Identify the target (VM, container, static host, CDN), the environment (dev, staging, production) and who approves a production change. Confirm anything unknown.
2. Run a clean production build from a locked dependency file; record Node or runtime version and the commit hash being shipped.
3. Separate configuration from code: list required environment variables by name only, keep values in the platform secret store, and fail startup if one is missing.
4. Choose the port and proxy layout from the project's port registry rather than a framework default; bind the app to localhost and expose only the proxy.
5. Configure TLS (certificate issuance, renewal date, redirect HTTP to HTTPS, HSTS) and security headers such as Content-Security-Policy.
6. Set caching: long immutable Cache-Control for hashed assets, no-cache for index.html, and CDN invalidation for changed paths.
7. Add a health endpoint and a smoke test; deploy side by side (blue-green or symlink swap) and switch traffic only after the check passes.
8. Write the rollback step (previous artifact, config version, database migration compatibility) and test it once.

## Output
- Deployment runbook with exact commands.
- Config templates with placeholders only.
- Release record: commit, artifact, time, approver, rollback command.

## Verify
- Request over HTTP redirects to HTTPS and the certificate chain validates.
- A deep link and a hard refresh both load, and a changed asset is served fresh.
- The rollback command was executed in staging and restored the previous version.
