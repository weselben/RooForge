---
name: research
description: Investigate a question against high-trust primary sources and publish findings in the configured issue tracker. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/research/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

For authorized background research in T3 Code, call `orchestrator_capabilities` once before the first `delegate_task`. Start a fresh delegate with `role: "research"` and `mode: "async"` and follow `next`. Use a separate T3 worktree only if the research should edit an isolated checkout. If already delegated, perform the research directly.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Publish the findings with `git-issue-tracker`, citing each claim's source.
3. Link the resulting issue or comment with `link_issue` and report its URL. If the request requires structured JSON, return the result with `t3_submit_output`.
