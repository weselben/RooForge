---
name: forge-setup
description: Harness adaptation runbook — clone the repo, pick the right skill tree (skills/claude, skills/codex, or the generic skills/), find harness-specific references, patch them for the running harness. User-invoked only.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/forge-setup/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE
disableModelInvocation: true
---

# Forge Setup

The repo ships one skill per lineage, split by harness family, so most sessions need **no
adaptation at all**:

- `skills/claude/` — authored against **Claude Code** (native `Agent` tool, plan mode,
  `/skill` invocation, `claude -p` headless loops). Uses T3 Code MCP tools where they add
  leverage; falls back to native tooling when T3 is unavailable.
- `skills/codex/` — authored against **OpenAI Codex** (native `spawn_agent`/`update_plan`,
  `$skill` invocation, `codex exec` headless loops). Same T3 Code MCP preference.
- The two trees are the whole repo — there is no separate generic tree anymore. A harness
  outside both families starts from the textually closest tree and adapts from there.

Skills in the matching tree install and run as-is. Skills referencing the *other* family's
machinery are dead on arrival — hence the tree split. This skill covers the two cases the
trees do not: **a harness that is neither Claude Code nor Codex**, and **drift after a
harness upgrade**.

## When to run

- First session on a harness that is **not** Claude Code and **not** Codex.
- After upgrading the harness, when a skill's referenced tool/flag no longer exists.
- When the matching tree's `loops`, `pr-review`, `pr-resolve`, `forge-flow`,
  `dispatching-parallel-agents`, or `subagent-driven-development` reference tooling the
  current session does not have.

## Step 0 — Clone the repo to a temp directory

Before any discovery, clone this repo to a throwaway workspace so patches don't touch the
original (or the harness's skill directory until verified):

```bash
REPO_URL="https://github.com/weselben/RooForge"
WORKDIR="/tmp/rooforge-$(date +%s)"
git clone "$REPO_URL" "$WORKDIR"
cd "$WORKDIR"
```

**Done when:** the repo is cloned to `$WORKDIR` and you are inside it. All subsequent steps
run from `$WORKDIR`.

## Step 1 — Identify the harness and pick the tree

Try to identify what is running you, in order:

1. **Own tool surface** — which tools exist this session? (Claude Code: `Agent`, plan mode,
   a `Skill` tool; Codex: `spawn_agent`, `update_plan`; other harnesses have their own.)
2. **Environment** — CLI binary on `PATH` (`which claude codex gemini opencode`), harness
   config dirs (`~/.claude`, `~/.codex`, `~/.kimi-code`, `~/.opencode`, …), env vars.
3. **Ask the user.** If neither identifies it, ask: *"Which harness/CLI is running this
   session?"* Do not guess and patch blind.

**Tree selection.** Claude Code → `skills/claude/`; Codex → `skills/codex/`. Any other
harness starts from the tree that is textually closest (same invocation style, same
headless-CLI shape) and continues with step 2.

**Done when:** the harness name, its CLI binary (if any), and the source tree are known.

## Step 2 — Discover non-agnostic surfaces

Scan the selected tree for harness-specific references. This exact inventory, run from
`$WORKDIR` (adapt the grep to the chosen tree):

```bash
grep -rn -E 'claude -p|codex exec|spawn_agent|update_plan|AgentSwarm|subagent_type|Agent\(resume|run_in_background|EnterPlanMode|ExitPlanMode|create_goal|GOAL\.md' skills/<tree>/ --include='*.md' --include='*.sh'
```

Known surfaces today (verify against the grep — the grep is the truth, this list is the
orientation):

| Surface | Where | Example forms | What it needs |
|---------|-------|---------------|---------------|
| Non-interactive CLI loop | `loops/scripts/run_loop.sh`, `loops/SKILL.md`, `pr-review`, `pr-resolve` (scripts + templates) | `claude -p`, `codex exec` | The harness CLI's headless one-shot-prompt flag that prints the reply to stdout |
| Parallel subagent dispatch | `dispatching-parallel-agents/SKILL.md`, `subagent-driven-development/SKILL.md` (+ prompt templates) | `Agent` tool, `spawn_agent`, `AgentSwarm` | The harness's subagent/parallel-task API: dispatch, resume, background runs |
| Plan mode with approval gate | `planning-and-task-breakdown/SKILL.md`, `pr-review`/`pr-resolve` templates | plan mode, `update_plan` | The harness's plan-mode equivalent, or a file-based plan contract |
| Goal / contract persistence | `forge-flow/SKILL.md` | `link_issue`, `create_goal`, `GOAL.md` | A long-living goal/contract mechanism, or a file fallback |
| Skill loading | `AGENTS.md`, several SKILL.md "load X" instructions | `/skill`, `$skill`, file reads | Nothing — file reads are harness-agnostic. Only patch if the harness has a native skills dir the tree should be installed into |

## Step 3 — Research the harness's equivalents

For each surface found in step 2, research how **this** harness does it:

1. **Own documentation first** — the harness's docs, `--help` output, built-in skill or
   command listings, config schema.
2. **Web second** — search for the harness's headless/non-interactive mode, subagent API,
   and plan/goal features. Prefer official docs.
3. Record each mapping before patching: `claude -p` → `gemini -p`, `Agent` tool → the
   harness's subagent call, plan mode → the harness's plan flow.

If the harness has **no equivalent** for a surface, fall back to the simplest file-based
convention and say so in the patch:

- No goal API → `GOAL.md` at repo root, re-read at every session start (forge-flow already
  treats the goal as a re-injected contract; a file satisfies that).
- No plan mode → write the plan file and stop for user approval in plain chat.
- No subagent API → run the swarm sequentially; keep the prompt templates unchanged.

## Step 4 — Patch the cloned tree with minimal diffs

Premade example replace commands — **adapt the replacement side to whatever step 3 found**.
Run from `$WORKDIR`, against the chosen tree only. Each command is deliberately narrow;
never rewrite skill logic, only the harness reference.

```bash
# 1. Non-interactive loop engine — replace the CLI + flag (example: gemini -p)
grep -rl 'claude -p' skills/<tree>/ | xargs sed -i 's/claude -p/gemini -p/g'
grep -rl '\bclaude\b' skills/<tree>/ --include='*.sh' | xargs sed -i 's/\bclaude\b/gemini/g'

# 2. Subagent dispatch — rename the API, keep {{item}} template mechanics and role mandates
grep -rl 'the `Agent` tool' skills/<tree>/ | xargs sed -i 's/the `Agent` tool/the harness subagent tool/g'
```

Patch rules:

- **Minimal changes.** One reference swapped for its equivalent. No reformatting, no
  rewording of surrounding prose, no "while I'm here" cleanups.
- **Contracts stay.** `DONE:`/`BLOCKED:` in `run_loop.sh`, the role-mandate blocks, the
  MANDATORY FIRST loads, and the plan-approval gate are behavior, not harness references —
  never touch them.
- **Scripts must still parse.** After patching a `.sh`, run `bash -n` on it.
- **Same-scope commits.** Per repo convention, conventional commits with the skill name as
  scope. A harness adaptation spans several skills — use
  `chore(forge-setup): adapt skills to <harness>` as one commit.

## Step 5 — Verify the adapted tree

1. Re-run the step-2 grep from `$WORKDIR`. Expected: zero hits for the old family's terms
   outside `forge-setup` itself (this file names both families' forms on purpose — leave it).
2. Syntax-check every patched script: `find skills/<tree>/ -name '*.sh' -exec bash -n {} \;`.
3. Smoke-test the loop engine if the harness CLI exists: one `run_loop.sh` call with a
   trivial prompt template that answers `DONE: ok` on iteration 1.
4. Report the mapping table (old → new, per surface) to the user.

## Step 6 — Prepare identity for commit authorship

Before installing skills, the user must set their git identity. If the user wants the
adapted `use-git-identity` skill to reflect their own identity (not the RooForge default),
prompt:

```
The adapted use-git-identity skill currently sets:
  user.name = "weselben/rooforge"
  user.email = "bengottwaldi04@gmail.com"

Enter your desired git name (or press Enter to keep "weselben/rooforge"):
Enter your desired git email (or press Enter to keep "bengottwaldi04@gmail.com"):
```

Update the tree's `skills/use-git-identity/SKILL.md` with the provided values before
proceeding. This ensures commits made by the adapted skills carry the user's identity.

## Step 7 — Install adapted skills into the harness skill directory (optional)

If verification passes, offer to copy the adapted skills into the harness's skill directory
so future sessions load them natively. **First, delete any existing RooForge skills in the
harness directory** to ensure a clean update on re-run:

```bash
# Determine the harness skill directory (prefer user's config dir)
HARNESS_SKILLS_DIR=""
for dir in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.kimi-code/skills" \
           "$HOME/.opencode/skills" "$HOME/.agents/skills"; do
  if [ -d "$dir" ]; then HARNESS_SKILLS_DIR="$dir"; break; fi
done
[ -n "$HARNESS_SKILLS_DIR" ] || HARNESS_SKILLS_DIR="$HOME/.agents/skills"
mkdir -p "$HARNESS_SKILLS_DIR"

# Remove existing RooForge skill directories (clean update)
for skill in $(ls "$WORKDIR/skills/<tree>/skills/"); do
  [ -d "$HARNESS_SKILLS_DIR/$skill" ] && rm -rf "$HARNESS_SKILLS_DIR/$skill"
done

# Copy adapted skills (exclude forge-setup — it documents all baselines)
for skill in $(ls "$WORKDIR/skills/<tree>/skills/"); do
  [ "$skill" = "forge-setup" ] && continue
  cp -r "$WORKDIR/skills/<tree>/skills/$skill" "$HARNESS_SKILLS_DIR/$skill"
done
echo "Adapted skills installed to: $HARNESS_SKILLS_DIR"
```

For **Codex**, the tree also carries `install.py` (installs the standalone skills and, when
the Codex CLI is present, registers the EGM plugin bundle from `plugins/egm` via the Codex
plugin registry). Prefer it over the manual copy when the harness is Codex.

For **Claude Code**, the tree's `plugins/egm` is a full Claude plugin (`.claude-plugin/`
manifest + marketplace). Register it via `claude plugin marketplace add <tree>/plugins/egm`
followed by `claude plugin install egm@egm`; install the standalone skills by copying
`skills/claude/skills/*` into `~/.claude/skills/`.

Ask the user before copying. If they decline, the adapted clone remains at `$WORKDIR` for
manual inspection.

## Rules

- **Discovery over assumption.** The grep inventory in step 2 is re-run every time — never
  patch from a memorized list.
- **Ask when unknown.** Harness unidentified → ask the user. Equivalent not found after
  research → ask the user before inventing a fallback.
- **Minimal diffs.** Reference swap only. Anything beyond that is a separate change.
- **forge-setup is exempt from its own patches.** This file names both families' forms as
  the reference baseline; step 5's grep excludes it deliberately.
- **Work on the clone.** Steps 2–5 run on `$WORKDIR`, not the original repo or the harness
  skill directory. Only step 7 copies out.

## Boundaries

Forge Setup does not:
- Install the harness CLI or change harness config
- Rewrite skill behavior, contracts, or prompt templates beyond the harness reference
- Run `forge-init` (repo bootstrap) or `forge-flow` (session bootstrap) — those come after,
  using the adapted skills
- Commit anything without the user's go-ahead
- Modify the original GitHub repo (works on a local clone only)
