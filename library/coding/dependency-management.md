---
name: dependency-management
group: programming-software-engineering
description: "Audit, upgrade, pin and prune third-party packages with lockfile discipline and semver risk checks. Use for version conflicts, vulnerable or outdated libraries, and major-version bumps."
keywords_th: ["จัดการ dependency", "อัปเดตแพ็กเกจ", "อัปเกรดไลบรารี", "เวอร์ชันชนกัน", "ช่องโหว่ไลบรารี", "lock file"]
keywords_en: ["lockfile", "semver", "transitive dependency", "version conflict", "outdated packages", "package audit", "SBOM"]
related: ["dependency-tracking", "vulnerability-management", "patch-management", "technical-debt-analysis"]
defers_to: ["engineering-core"]
---
# dependency-management

## When to use
- Bumping a library across a major version and needing to know what will break.
- Resolving a version conflict, or a transitive dependency resolved at an unsafe version.
- Auditing a project for outdated, unmaintained, unused or license-incompatible packages before a release.

## When NOT to use
- Tracking task or team dependencies in a project plan: use `dependency-tracking`.
- Patching OS or server packages and CVE rollout: use `patch-management`.

## Procedure
1. Identify the ecosystem and its manifests (package.json, pyproject.toml or requirements.txt, pom.xml, go.mod, Cargo.toml, *.csproj) and confirm the lockfile exists and is committed.
2. Print the resolved tree (e.g. npm ls, pipdeptree, mvn dependency:tree, go mod graph, cargo tree) and separate direct from transitive packages. Confirm which commands the environment actually provides.
3. List outdated and vulnerable packages with the ecosystem's own audit command (npm audit, pip-audit, etc. - confirm availability) and record advisory IDs.
4. Classify every bump as patch, minor or major per semver; read the changelog or release notes for breaking changes and check the license of new versions.
5. Upgrade one logical group at a time. Use overrides/resolutions for transitive fixes only, with a comment naming the advisory and the removal condition.
6. Regenerate the lockfile and do a clean install from it (e.g. npm ci), then run tests, type check and build.
7. Remove unused declared packages after confirming no dynamic imports or plugin loading reference them.

## Output
- Manifest and lockfile diff.
- Table: package, old version, new version, semver level, reason, risk, rollback step.
- List of deferred upgrades with the blocking reason.

## Verify
- A fresh checkout installs from the lockfile alone and passes tests and build.
- The tree has no duplicate copies of one package at conflicting major versions.
- The audit finding count is not higher than before the change.
