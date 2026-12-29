---
name: forge-cleanup
description: "Remove stale Forge worktrees, scratch files, and local branches with explicit per-item confirmation."
disableModelInvocation: true
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/forge-cleanup/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Forge Cleanup

Use only when the user asks to clean up Forge artifacts. Inspect first, then propose one item at a time. Default to keeping.

## Candidates

- Scratch files: `/tmp/pr-review-*.md`, `/tmp/resolve-*.md`, `/tmp/review-*.diff`, `/tmp/forge-*.md`, `/tmp/*.loop.out`.
- Worktrees under `.worktrees/` whose branch is merged or absent from `origin`.
- Untracked files and local `feat|fix|chore|hotfix` branches without an upstream, excluding the current branch.

## Rules

- Confirm every removal separately; empty input means skip.
- Never touch committed history, remote state, the current branch, or another user's worktree.
- After removals, report only what was removed and the final branch or commit.
