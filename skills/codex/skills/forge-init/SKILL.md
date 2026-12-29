---
name: forge-init
description: "Create or update a local AGENTS.md Forge contract for one repository, then capture repo-specific rules."
disableModelInvocation: true
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/forge-init/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Forge Init

Use once per repository. Preserve the user's existing instructions.

## Steps

1. Check `AGENTS.md` at the repository root.
2. If it is missing, create a short local contract: Forge is available for map → resolve → plan → implement → verify → review; skills are loaded on demand; repo-specific facts go below the contract.
3. If it exists, append only missing Forge contract facts and keep all existing rules intact.
4. Load `grilling` and ask about this repository in small waves. Add only durable, non-obvious rules that cannot be inferred from the code.
5. Ask the user to confirm the final contract.

## Rules

- Do not commit or stage `AGENTS.md`; it is local.
- Do not restate what code, build files, or existing docs already show.
- Do not change Git identity here; use `use-git-identity` if needed.
- Do not chart maps or create tickets; that belongs to Forge and Wayfinder.
