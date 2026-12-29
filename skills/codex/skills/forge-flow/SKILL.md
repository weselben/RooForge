---
name: forge-flow
description: Resolve the project and map for an active Forge effort, then prepare its branch when implementation begins.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/forge-flow/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Forge Flow

1. Identify the target repository from the user's request or the current T3 project. In a workspace with several repositories, tie the task to one before selecting a tracker or branch.
2. Load `git-issue-tracker`. When the user supplies a map URL or issue number, read that map. Otherwise check `list_thread_issues` and, if needed, `list_issues` for an open `wayfinder:map` in the same project. Use the user's milestone or issue context to narrow the results. If the choice remains ambiguous, ask. If there is no map, hand off to Wayfinder's charting mode. Use `link_issue` when taking on a map.
3. Treat the map as the durable record of scope. Reuse an existing goal for it. If the user asks for a persistent Codex goal, create it with `create_goal` and include the map URL, objective, and completion criterion. Read an existing `GOAL.md` if the project uses one.
4. At implementation, honour an explicit base branch. Reuse an existing branch associated with the map by checking, in order, the map body for `## Feat branch`, local `feat/<slug>*` branches, then an open PR with that head. For a new branch, derive `feat/<slug>` from the map title and base it on the repository's default branch or the local ref containing required unpublished work. Use `using-git-worktrees` when isolation is needed. Use T3's delegated worktree flow for separate implementers, with the committed base in the brief.
