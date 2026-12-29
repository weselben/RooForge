---
name: subagent-driven-development
description: Coordinator-driven parallel implementation — dispatch one implementer subagent per task in its own worktree, per-task review, fix loop, integrate. Use for authorized T3 Code subagent work when an approved plan has independent tasks ready.
source: https://raw.githubusercontent.com/obra/superpowers/main/skills/subagent-driven-development/SKILL.md
license: MIT (obra/superpowers) — licenses/superpowers-LICENSE

---

# Subagent-Driven Development

You are the coordinator. Dispatch a fresh implementer per task — each in its own worktree — review every task (spec compliance + code quality), integrate branches locally. Your context stays clean for coordination.

**Leading word: dispatch + report.** Every implementer reports back with the four-item contract (branch, commits, tests, summary). You integrate; subagents never merge.

## Hard rules

- Task branches FROM the PR integration branch (`dev`, `feat/*`, `fix/*`), merge back INTO it only. **Never `main`/`master`** — main changes only via PR.
- One T3-managed worktree per implementer, created from the coordinator's integration-branch commit. Record the branch and commit SHAs the implementer returns.
- Worktrees share the object store: subagent commits are visible to you immediately. Integration is local merge — no push between subagents and coordinator.
- Subagents never merge, never present options. They commit in their worktree, verify, report. **You** decide integration.
- **MANDATORY FIRST** in every subagent prompt. Implementer: `using-git-worktrees` + `conventional-commits` + `caveman-commit` + `verification-before-completion`. Reviewer: add `caveman-review`.
- **No-ambiguity prompts.** Resolve named RooForge skills through Claude Code's skill catalog or from the adapted RooForge checkout. Give the child exact skill paths when they are outside its catalog. Every subagent prompt includes **broader context** (plan, why, what came before, what comes after) AND **task context** (exact files, exact commands, exact output). STE100 prose: one meaning per word, short sentences, active voice. The subagent must never need to ask a clarifying question — that signal means the prompt was incomplete.

## Steps

### 1. Setup

1. Read the plan once. Note Global Constraints. Create a todo per task.
2. Determine the PR integration branch (`dev`/`feat/*`/`fix/*`, never `main`/`master`). If unclear, ask before any work.
3. Confirm the coordinator's T3 checkout is on the integration branch. Record its initial HEAD for the final review and the committed base SHA for each task. Commit any authorized prerequisite changes before dispatch so the child worktrees contain them.
4. **Pre-flight scan** for conflicts (contradictory tasks, plan text mandating something review treats as a defect). Batch into one question for the user before execution.

**Done when:** integration branch and committed base are confirmed, and every task brief names its setup and baseline checks.

### 2. Dispatch implementers

1. Call `orchestrator_capabilities` once before the first `delegate_task` in the thread. Check it again only after an error or if the user names a different provider. Inherit the parent's provider and model unless the user specifies otherwise. If the requested provider or model is unavailable, report it and keep the requested routing.
2. Render [`implementer-prompt.md`](implementer-prompt.md) once per task. Fill `{{item}}` with the full spec, expected base SHA, setup and baseline commands, binding global constraints, and the return contract. Place the **MANDATORY FIRST** block at the start of the brief.
3. Call `delegate_task` once per implementer with `role: "implementation"`, `isolation: "worktree"`, and the rendered brief as `task`. Use `mode: "async"` for independent tasks. T3 creates each checkout. The implementer verifies the expected base and runs the baseline in that checkout before editing. Start dependent tasks after their prerequisites are integrated.
4. Save each `taskId` and `childThreadId`. If a delegate asks for input, use `t3_pending_request` to inspect the pending question. Pass only information the coordinator can provide. Follow the tool's `next` while work runs. Use `task_status` only after a completion notification if you need the result. Cancel active work you are replacing or no longer need with `task_cancel`.

Keep moving without check-ins. As each implementer returns, handle its report, dispatch its reviewer, run the fix loop until review is clean/parked/BLOCKED.

### 3. Handle the implementer report

Implementers report one of four statuses:

- **DONE** — dispatch the task reviewer.
- **DONE_WITH_CONCERNS** — read concerns. Correctness/scope doubts: address before review. Observations: note and proceed.
- **NEEDS_CONTEXT** — provide missing context, resume or re-dispatch.
- **BLOCKED** — assess: context problem → provide; needs more reasoning → bigger subagent; too large → split; plan wrong → escalate to human.

Never rush an implementer asking questions — answer clearly and completely.

### 4. Per-task review

After each DONE, record BASE (integration-branch head the task branched from — **never `HEAD~1`**, truncates multi-commit tasks). Generate the diff:

```bash
git log --oneline <BASE>..<HEAD>  > /tmp/review-<task-slug>.diff
git diff --stat <BASE>..<HEAD>   >> /tmp/review-<task-slug>.diff
git diff -U10   <BASE>..<HEAD>   >> /tmp/review-<task-slug>.diff
```

Dispatch a fresh `delegate_task` with `role: "review"` on the same environment. Set `isolation: "shared"` for read-only access to the diff and Git objects. Explicitly forbid code edits. Include: task spec, implementer report, diff path, binding global constraints verbatim. Reference template: [`task-reviewer-prompt.md`](task-reviewer-prompt.md) — fill in TASK_SPEC, REPORT, BASE_SHA, HEAD_SHA, and the diff path. Both verdicts required: spec compliance AND task quality. Implementer self-review never replaces this.

⚠️ "cannot verify from diff" items don't block — resolve each yourself before completion.

### 5. Fix loop

Triggers: spec ❌, Critical/Important finding, or confirmed ⚠️ gap. Two exits:

- **Minor findings** — record as deferred for final review.
- **Plan-mandated findings** — present beside plan text, ask which governs.

Everything else loops, **5 rounds max per task**:

- **Rounds 1–3:** except for small findings you can fix directly, read the original implementer's thread with `t3_thread_read`, then send the open findings verbatim via `t3_thread_send`. This continues implementation in the same T3 checkout. Keep the returned task ID and follow its next action.
- **Rounds 4–5:** start a new `delegate_task` with `role: "implementation"` and `isolation: "worktree"`. Include the previous task's commit range, the expected base for the fresh checkout, and the open findings. Have the implementer carry the prior task commits forward in order, by fast-forward or cherry-pick as appropriate, before applying fixes. Review only the new fix range from the carried-forward head.
- Every round: run the covering tests, commit, and record the fix with the test command and result. The implementer returns the usual contract for delegated fixes.
- When a round needs delegated re-review, start a new `delegate_task` scoped to the fix range only, using [`re-review-prompt.md`](re-review-prompt.md). Set FIX_BASE to the previous reviewed head or its equivalent after carrying commits forward.

**Breaker.** Round 5 still has findings? Stop dispatching, adjudicate each:

- Reviewer wrong / contestable → park with ruling (final review sees both).
- Real but nothing downstream builds on it → park with "real, deferred".
- Real and load-bearing → STOP. Report BLOCKED with finding, plan text collision, fix history.

Adjudicate only at the cap. Record every ruling. Fix small findings directly after the implementer stops editing the checkout. Verify them yourself when no other changes need delegated re-review.

### 6. Integrate & finish

1. Merge each task branch into the integration branch locally via squash: `git merge --squash <verified-task-head-sha>` followed by a Conventional Commit on the checked-out integration branch. One commit per task on the integration branch, each a natural Conventional Commit (e.g. `feat(api): add user profile endpoint`). **Never `main`/`master`.**
2. Run full test suite on merged result. **Red:** stop, leave everything in place, investigate (nothing pushed, merge is local + recoverable).
3. **Green:** continue to the final whole-branch review. After that review is clean, load `finishing-a-development-branch` for handoff, cleanup, and any authorized PR creation. Leave T3-managed checkouts to T3.

Before declaring integration complete, load `verification-before-completion` — check each subagent's claimed state against `git status` and full suite run, not against the summary it returned.

### 7. Final whole-branch review

After all tasks are integrated, dispatch one new read-only `delegate_task` with `role: "review"` over the full integration-branch range. Use the inherited model unless the user specifies a different one. Include deferred and parked findings.

If findings return, fix small findings directly. Dispatch at most one implementer in a T3-managed worktree for the remaining list. Run the suite on the updated integration branch. Start one new, scoped review delegation for any delegated fixes, then adjudicate residuals. **No second fix wave** — surface residual load-bearing findings to the user at handoff.

## Failure modes (no-ops → positive form)

| Excuse | Reality |
|--------|---------|
| "Close enough on spec" | Spec gaps = not done. Fix, or hit the cap and adjudicate. |
| "I'll fix it myself, dispatching is overhead" | Fix and verify small findings directly. Send larger fixes to the implementer for a scoped re-review. |
| "One more round will converge" | Past the cap, rounds don't converge. Adjudicate and route. |
| "This finding is obviously wrong" | Adjudicate only at the cap, record every ruling. |
| "The fix was small, skip re-review" | Unreviewed fixes = regressions. Every delegated fix round ends with re-review. |
| "Subagents can share one worktree" | Parallel agents in one tree collide. One per task. |
| "Subagents should push their branches" | Worktrees share object store. Local merge. |
| "Merge everything to main when done" | Main changes only via PR. |