---
name: pr-resolve
description: "Resolve PR review findings — reads caveman-review findings, dispatches one resolver subagent per finding group into its own worktree, commits under user's git identity, pushes to PR head branch, replies under each review thread with the resolving commit SHA. Triggers: \"resolve review comments\", \"fix PR feedback\", \"address review findings\"."
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/pr-resolve/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# pr-resolve — turn review findings into pushed commits

`pr-resolve` consumes what `pr-review` produces. Findings in, resolved threads out. Every resolver works in its own worktree off the PR head branch; every commit carries the user's git identity; every resolved finding gets a thread reply naming the commit SHA.

**Leading word: triage.** Each finding becomes resolve / skip / answer — never batched into the summary and left silent.

## T3 Code workflow

1. **Pin the PR head.** Use `pull_request_read` with `include: ["threads"]`. Follow `conversation.nextCursor` until all relevant threads are available. Keep each `reviewThreadId`, the reviewed head SHA, and the PR head branch. Group actionable threads by file or concern. Triage each as resolve, skip with reason, or answer.
2. **Fix.** Confirm the coordinator's checkout contains the reviewed PR head. Handle small fixes directly. For independent groups that need a delegate, call `orchestrator_capabilities` once before the first `delegate_task`, then start each with `role: "implementation"` and `isolation: "worktree"`. Pass the expected head SHA, open findings, verification commands, and the MANDATORY FIRST loads in `scripts/templates/resolve-loop.md`. Follow each `next`. Keep the thread-to-commit mapping and integrate verified commits locally. Start a new read-only delegation for any delegated re-review.
3. **Verify and publish.** Run the full suite on the integrated branch. If publishing was authorized, confirm the remote head is still the expected head, push only the PR head branch, then call `link_pull_request` with the full URL. Re-read the PR to confirm the published head. Handle new reviews or a moved head before replying.
4. **Reply.** When replying was authorized, use `pull_request_respond` once per thread with `reviewThreadId` and a body naming the published resolving commit or the reason for skipping. Set `resolved: true` only when authorized to resolve that thread. Check existing replies after retries to avoid duplicates. Post one summary via `pull_request_respond` without a thread ID. Format public feedback with `ste100`.
5. **Handoff.** Report the PR URL and the summary comment link if returned. If asked to monitor, or an authorized action still waits on checks, use `watch_pull_request` and end the turn. Leave T3-managed checkouts to T3.

## Standalone fallback

When T3 is unavailable or the user requests CLI tooling, use the forge CLI to read, reply, and resolve threads. `scripts/resolve-loop.sh <findings-file> <worktree> [max_iter]` runs the standalone loop over `scripts/templates/resolve-loop.md` in an existing isolated checkout. The `DONE:` / `BLOCKED:` contract and skill loads apply in either harness.

## Boundaries

- Does not produce findings — that is `pr-review`.
- Does not resolve findings outside PR scope — out-of-scope gets a thread reply explaining why, not a commit.
- Does not merge the PR — the user merges.