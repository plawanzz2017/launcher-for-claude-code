---
name: git-workflow
group: programming-software-engineering
description: "Design and run branching, commit, rebase/merge, conflict resolution and history recovery in git. Use when choosing a branch strategy, cleaning commits, or recovering lost work."
keywords_th: ["git branch", "รวมโค้ด", "แก้ conflict", "rebase", "commit message", "กู้ commit", "กลยุทธ์ branch"]
keywords_en: ["merge conflict", "rebase vs merge", "conventional commits", "reflog", "trunk-based", "cherry-pick", "force-with-lease"]
related: ["release-management", "issue-tracking", "ci-cd-pipeline"]
---
# git-workflow

## When to use
- Choosing or documenting a branching model (trunk-based with short-lived branches vs GitFlow) for a team.
- Resolving a merge or rebase conflict, or squashing messy commits before review.
- Recovering commits after a bad reset, rebase or deleted branch.

## When NOT to use
- Judging the quality of the changes in a diff: use `code-review`.
- Tagging, versioning and shipping a release: use `release-management`.

## Procedure
1. Inspect state first: git status, git branch -vv, git log --oneline --graph -20. Identify the base branch, the remote and any uncommitted work.
2. Follow the repo's existing convention (CONTRIBUTING, branch protection rules) before proposing a new one.
3. Name branches by type and ticket and write commits as Conventional Commits (type(scope): subject, imperative, about 72 characters or fewer) with one logical change per commit.
4. Sync with git fetch. Rebase unpublished local branches onto origin/<base>; merge instead for branches others have pulled.
5. For conflicts list files with git diff --name-only --diff-filter=U, resolve per hunk, rerun tests, then continue. Never commit leftover conflict markers.
6. Rewrite history (git rebase -i) only on unpublished commits. If a force push is unavoidable on your own branch use --force-with-lease, never plain --force, and get explicit approval first.
7. Before any reset --hard or branch deletion, note the SHA or create a rescue branch; recover with git reflog.

## Output
- The exact command sequence executed or proposed, in order.
- Resulting commit graph (git log --graph) and the branch/commit naming rules agreed.
- Rollback command for each destructive step.

## Verify
- git diff of the final tip against the pre-rebase tip shows only the intended changes (compare with git range-diff).
- Tests and build pass on the rebased or merged result, not just before it.
- No shared branch was force-pushed and no unmerged work was lost (check reflog).
