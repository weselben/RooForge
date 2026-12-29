---
name: forge
description: Coordinate an existing Forge map or a requested new Forge effort across decision tickets, planning, implementation, verification, and pull request review.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/forge/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Forge

Use this workflow when the user asks to start or resume Forge, or the task is part of an active Forge map. Start with `forge-flow` and `wayfinder`. Work in the target repository and tracker. Use `caveman` for chat when requested and `ste100` for Forge prose.

## Work through a Forge effort

1. **Map.** Use `forge-flow` to find the map in the selected T3 project. Use `wayfinder` to chart it when authorized or to load the existing map and GitHub milestone context. If there are multiple candidate maps, use the requested map or ask the user to choose. If independent research needs delegation, use `dispatching-parallel-agents` and include the Forge role, phase, and output destination in each brief.
2. **Resolve.** Work the requested ticket or the next eligible decision. Use `deep-research`, `prototype`, `grilling`, or `domain-modeling` as appropriate. Wayfinder owns claims, blockers, and recording decisions. After a grilling ticket, capture agreed terms and architectural decisions using the repository's glossary and ADR layout. Finish the current ticket before starting another unless the user has authorized parallel research. If open decisions remain but none can be worked, report their blockers and wait for the missing input.
3. **Plan.** Once required decisions are resolved, use `planning-and-task-breakdown`. Present the ordered plan for approval before implementation, or use the plan the user already approved. If Plan mode is active, wait for the user to switch to execution.
4. **Implement and verify.** Prepare the feature branch using `forge-flow` when implementation begins. Use `subagent-driven-development` for authorized parallel implementation in separate T3 worktrees. Work sequentially when delegation is not in scope. Use `resolving-merge-conflicts` as needed and `forge-docs` for affected documentation in repos using the Forge layout. Run `verification-before-completion` on the integrated branch.
5. **Draft the PR.** Use `creating-pull-requests` when the task includes PR creation. Keep the draft description aligned with the verified branch and follow the T3 PR linking rules.
6. **Review and resolve.** Use `pr-review` for an independent review of the current head and `pr-resolve` for requested fixes. Post reviews or replies where authorized. Re-check the head after fixes. When asked to monitor, or when an authorized merge is waiting on checks or review, follow the T3 PR watch workflow.

## Sidecar skills

Load these when they fit the work: `12-factor-app` for cloud applications, `kiss-principle` for simplicity, `frontend-design` for interfaces, `forge-tailwindcss-conventions` for Tailwind, `forge-eu-accessibility` for EU accessibility, and `forge-seo` for SEO.
