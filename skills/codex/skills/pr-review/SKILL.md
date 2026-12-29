---
name: pr-review
description: "Review a GitHub PR or local branch with hard-rule validation and an independent review producing caveman-review findings. When authorized, PR mode posts ONE review under the authenticated user's identity; local mode returns findings. Triggers: \"review this PR\", \"review owner/repo#123\", \"PR review\", \"review branch feature/example\"."
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/pr-review/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# pr-review — worktree-isolated PR review

Two phases cover deterministic validation and independent review. Use read-only diffs for review and an isolated checkout when tools need the target files. Framework- and language-agnostic.

**Leading word: validate-then-review.** Hard rules first (no LLM), then the loop.

Two modes, picked by the first arg to `scripts/review-loop.sh`:

- **PR mode** (target = `owner/repo#n`) — full pipeline: validate → review → post → handoff. The remote PR is the source of truth; `pr-resolve` reads it.
- **local mode** (target = branch or slug) — review only. Findings land in a scratch file for the calling orchestrator's fix loop.

## T3 Code workflow

1. **Pin the target.** For a PR, read an available stored guide with `read_pull_request_guide`, then call `pull_request_read` with `include: ["diff"]`. Record `headSha` and `baseBranch`. Follow `diff.nextCursor` until the patch is complete. If T3 cannot supply a complete patch, fetch the exact refs and use Git or the configured forge CLI. For a local branch, use immutable base and head SHAs with `git diff`.
2. **Validate.** Write the complete patch to a scratch file and run `scripts/validate.sh <diff-file>`. Include each `FAIL:` in the findings. Keep the patch outside the commit.
3. **Review.** Start a fresh read-only `delegate_task` with `role: "review"` under T3 Code. Call `orchestrator_capabilities` once before the first delegate. Pass the pinned SHAs, diff path, validation results, exact return format, and the MANDATORY FIRST skill loads from `scripts/templates/review-loop.md`. Use an isolated worktree if checking or running the target tree is needed. A shared reviewer reads the supplied patch and Git objects only. Follow the returned `next`. Use `loops` if findings need another scoped iteration.
4. **Report or post.** Return findings locally unless posting was authorized. When authorized, read the PR again to confirm the same head, then call `pull_request_review` once with `verdict: "comment"`, `expectedHeadSha`, a summary body, and line comments. Use `side: "new"` for lines in the PR and `"old"` for removed lines in the base. Put findings without a valid anchor in the summary. If the head moved, review the new head before posting. Load `ste100` and `caveman-review` for the public review text.
5. **Handoff.** Report the findings, verification, and review link if posted. Remove only the scratch files owned by this run. Leave managed worktrees to T3. Use `write_pull_request_guides` only when the user asks to create or refresh PR guides.

## Standalone fallback

If T3 is unavailable or the user requests CLI tooling, use a Git worktree, `gh pr diff`, and `scripts/review-loop.sh <pr-ref-or-branch> <worktree> [max_iter]`. The script renders `scripts/templates/review-loop.md` and runs the standalone loop in `loops`. If posting is authorized, use one authenticated forge review with inline comments tied to the reviewed head.

## Boundaries

- Does not approve or request-changes — `--comment` reviews only; verdict is the user's.
- Does not fix findings — that is `pr-resolve`.
- Does not replace CI — `validate.sh` is hard rules, not a build.