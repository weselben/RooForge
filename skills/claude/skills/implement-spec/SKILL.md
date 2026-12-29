---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/implement-spec/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

Use the configured tracker. In T3 Code use `read_issue` and `list_issues` to gather the spec and tickets and `link_issue` for each issue actively taken on. Read the repo's tracker configuration for native dependency edges.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

In T3 Code, call `orchestrator_capabilities` once before the first delegate. Start one `delegate_task` per implementer with `role: "implementation"`, `isolation: "worktree"`, and `mode: "async"`. Pass the approved ticket, exact integration commit and accessible context pointers. Follow `next` and use `task_cancel` if work is replaced.

## Steps

1. Read the spec and tickets to understand the task graph.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open an authorized draft PR via `pull_request_create` after the first merge in step 5 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets.

4. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch. Each implementer subagent:
   - confirms the assigned T3 worktree starts at the integration commit before editing and reports a different base to the coordinator;
   - loads `tdd` to build the ticket;
   - merges the integration branch tip into its own branch before reporting done

5. Once an implementer completes, verify its commits and integrate them sequentially in the coordinator's checkout.

6. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

7. Once all tickets are complete, load `code-review` on the integration branch. Fix all issues raised by the code review in a single fresh **implementer subagent**.

8. If a draft PR exists, use `pull_request_update` for its body and keep the closing references. Post review reports via `pull_request_respond` and set `ready: true` only if authorized. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

9. Keep T3-managed checkouts under T3 control. Clean up standalone worktrees only after their work has landed.
