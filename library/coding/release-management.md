---
name: release-management
group: programming-software-engineering
description: "Plan and run a software release: SemVer bump, changelog, tagging, artifact checksum, rollout and rollback plan. Pick it when cutting a version or hotfix."
keywords_th: ["ออกเวอร์ชัน", "จัดการ release", "เตรียมปล่อยระบบ", "changelog", "แท็กเวอร์ชัน", "hotfix", "แผน rollback"]
keywords_en: ["semantic versioning", "release notes", "release branch", "hotfix", "git tag", "rollback plan", "release checklist"]
related: ["release-validation", "ci-cd-pipeline", "git-workflow", "regression-testing"]
---
# release-management

## When to use
- Cutting a new version (minor or major) from a release branch and needing a version number, changelog and tag.
- Preparing an urgent hotfix on top of the last released tag without pulling in unfinished work.
- Defining a rollout plan (canary, blue-green, staged percentage) with an explicit rollback trigger.

## When NOT to use
- Pre-release test sign-off only: use `release-validation`.
- Building or fixing the pipeline itself: use `ci-cd-pipeline`.

## Procedure
1. Read the last tag and `git log <last-tag>..HEAD`; list merged changes and confirm the branch strategy (trunk, release branch, or hotfix branch) with the user.
2. Choose the SemVer bump: MAJOR for breaking API, schema or config changes; MINOR for backward-compatible features; PATCH for fixes only. Flag any breaking change that is hidden in a minor bump.
3. Generate the changelog grouped by type (feat, fix, breaking, security). Use Conventional Commits if the repo follows them, otherwise group by hand. Link each entry to a PR or issue.
4. Check DB migrations and config changes: are they backward compatible with the previous version (expand/contract), so a rollback does not need a data restore?
5. Build the artifact from a clean checkout at the tagged commit. Record the SHA-256 checksum and dependency lock file hash.
6. Create an annotated tag (`git tag -a vX.Y.Z -m ...`). Do not push the tag or publish without explicit user approval.
7. Write the rollout plan: order of environments, canary size, health metrics and thresholds that trigger rollback, and the owner.
8. Write the rollback steps, including the previous artifact version and any data considerations.

## Output
A release package: proposed version number with justification, changelog, tag command, artifact checksum, rollout and rollback plan, and a list of open risks.

## Verify
- The version bump matches the worst change in the diff (a breaking change never ships as PATCH).
- The artifact rebuilds from the tag with the same checksum, or any difference is explained.
- The rollback path was walked through against the migrations, with no irreversible step left.
