---
name: creating-pull-requests
description: "Write clear, size-gated PR descriptions with mandatory AI disclosure. Load `ste100` for prose. Triggers: \"create a PR\", \"open a pull request\", \"update PR description\", or pushes a branch with PR intent."
source: https://raw.githubusercontent.com/tdhopper/dotfiles2.0/master/.claude/skills/creating-pull-requests/SKILL.md

---

# Creating & Updating Pull Requests

A PR description manages a reviewer's attention. Optimize for review speed: orient in 30 seconds, answer "what changed, why, and where do I start reading?" before they open the diff.

## Critical rules

- **Draft mode.** Always create PRs with `draft: true` in T3 Code or `--draft` with GitHub CLI. User marks ready.
- **Conventional title.** PR title is a Conventional Commit: `type(scope): summary` (lowercase scope, imperative summary, no trailing period). The squash merge uses the PR title as the commit message — non-conventional titles break CI release parsing. Load `conventional-commits` for the full spec.
- **AI disclosure.** End every body with: `---` + `_This PR description was generated with [AI assistance](https://raw.githubusercontent.com/tdhopper/dotfiles2.0/master/.claude/skills/creating-pull-requests/SKILL.md)._` No agent/model/tool named anywhere.
- **STE100 prose.** Load `ste100` before drafting. Its rules govern every sentence.
- **Size gate.** Classify by `git diff --stat` before drafting. Lock in the section budget.

## Steps

### 1. Detect & gather

In T3 Code, use `pull_request_read` with `include: ["body"]` for an existing PR and its `baseBranch`. Use `pull_request_list` if you need to locate the PR. For a new PR, use the requested base or the repository's default branch. Run the Git diff, stat, and log below against that base. Use the GitHub CLI metadata commands if T3 PR tools are unavailable or the user requests the CLI.

```bash
gh pr view --json number,title,body,baseRefName,url 2>/dev/null
BASE=$(gh pr view --json baseRefName -q '.baseRefName' 2>/dev/null || echo "main")

git diff $BASE...HEAD          # full diff
git diff $BASE...HEAD --stat   # shape
git log $BASE..HEAD --oneline  # commits
```

Read the actual diff. Search for supporting evidence — don't ask the user for what you can find.

**Done when:** diff read, shape known, links gathered.

### 2. Classify & draft

Check `git diff --stat` line count. Lock in size gate before writing:

| Size | Lines | Sections |
|------|-------|----------|
| Small | < 50 | TL;DR only |
| Medium | 50–200 | TL;DR + files table + ≤2 more |
| Large | 200+ | All that apply (files table + Reviewer notes mandatory) |

Sketch TL;DR first — it forces clarity. Fill only sections the gate allows.

**Done when:** every section written earns its space for this size.

### 3. Post-generation review

Re-read the diff. For each sentence:
1. Could the reviewer learn this from the diff? Cut it.
2. Starts with "This PR", "This change", "In this pull request"? Rewrite.
3. Section earning its space for this size? Cut the section.
4. Would you say this out loud? If not, simplify.

Confirm AI disclosure line closes the body, generic and unbranded.

**Done when:** checklist passes, disclosure in place.

### 4. Apply

In T3 Code, call `pull_request_create` with `draft: true`, the title, and the full Markdown body. It pushes and links the PR. For edits, call `pull_request_update` with the PR number and editable fields. Keep drafts in draft until the user asks to mark them ready. For authorized review or merge follow-up, use `pull_request_read` for the current head and checks, `ci_logs` for failures, and `watch_pull_request` when monitoring is requested or an authorized action still waits on checks. Link the PR after a separate push or takeover via `link_pull_request`.

If T3 PR tools are unavailable or the user requests GitHub CLI, write the body to a temporary file and use `--body-file`:

```bash
# Create
gh pr create --draft --title "..." --body-file /tmp/pr-body.md
# Update
gh pr edit <number> --title "..." --body-file /tmp/pr-body.md
```

**GitHub CLI:** Never pass the body inline via a heredoc or `--body`. If T3 linking is available, link a PR created through the CLI immediately.

**Done when:** PR exists with body; on update, body reflects current full branch state (not a changelog).

## Reference

### Title format

Conventional Commit: `type(scope): summary`. Load `conventional-commits` for the full spec. `type` is one of `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. `scope` is lowercase, in parentheses. `summary` is imperative, present tense, lowercase except proper nouns (`Bigtable`, `NATS JetStream`), no trailing period. Example: `fix(caching): use exclusive end indices for chunk boundaries`.

In this repository, `scope` is the name of the touched skill (e.g. `fix(creating-pull-requests): ...`). The example scopes in this file (`caching`, `chunking`, `ingestion`) show external-repository usage.

Non-conventional titles break release CI: the squash merge turns the PR title into the commit message, and semantic versioning parses that message. Never ship a PR without a conventional title.

**Noun stacking cap: 2 consecutive nouns max.** Three+ creates a garden-path — rewrite.

### TL;DR contract

Two sentences. First: problem with concrete number/error/example. Second: what the PR does. If it can't fit in two clean sentences, you don't understand the PR well enough.

### Files table (medium+)

Mark "start here" entry point. Every file needs a one-line "Why".

### Sections (use only what earns space)

| Section | When to include |
|---------|-----------------|
| **Why** | Problem not covered by TL;DR — before/after table, screenshot, numbers |
| **How** | Design decisions (not implementation play-by-play); sequential = numbered, parallel = bullets |
| **Reviewer notes** | One bullet per non-obvious fact. Bold headline. End with focus-area bullet if needed. |
| **Visual aids** | Before/after tables, mermaid diagrams, code snippets, screenshots — only when faster than prose. Use `<details>` for supporting evidence. |
| **Tests** | What's covered, what isn't, how to run. |
| **Follow-up** | Out-of-scope work this PR sets up — only if deliberately incomplete. |
| **Links** | Ticket, Slack thread, related PRs. Inline essential context; link for depth. |

### Cut these every time

- File-by-file narration (files table + diff cover this)
- Implementation play-by-play (describe design, not your steps)
- Motivation the ticket already explains (link it, one sentence)
- Obvious type/signature changes restated (say *why* it changed)
- Defensive disclaimers (put specific questions in Reviewer notes)
- Commit-message archaeology ("In the first commit I did X...")
- Any sentence the diff already tells the reviewer

### Writing quality (disclosed AI still earns attention)

- **Openers:** Never start with "This PR", "This change", "This commit", "In this pull request". Start with the subject/problem/fact.
- **Concrete > vague:** "p50 dropped 45 ms → 3 ms" not "improved significantly".
- **Variety:** Mix sentence structures. Repetitive bullets are a tell.
- **Self-contained:** Essential context inline. Links for depth, not sole reference.
- **6-month test:** A stranger reading `git log` understands why.

### Visual aids

Before/after tables, mermaid (<15 nodes), code snippets, screenshots — only when faster than prose. `<details>` for supporting evidence. `> [!IMPORTANT]` for breaking changes. Never decorate — illustrate.

## Reviewer-friendliness checklist

Before submitting:

- [ ] AI disclosure (generic, unbranded)
- [ ] Size gate honored
- [ ] Title: Conventional Commit `type(scope): summary`, ≤2 noun stack
- [ ] TL;DR: symptom + fix, concrete number
- [ ] No weak openers
- [ ] No diff echoing
- [ ] Files table marks "start here" (medium+)
- [ ] Focus area explicit if needed
- [ ] Visual aids: present where faster, absent where decorative
- [ ] 6-month test passes

## Examples

### Small PR — one-concern bug fix (~20 lines)

```
Title: fix(chunking): use exclusive end indices for chunk boundaries

## TL;DR

Chunking a 10-second stereo clip at 5-second boundaries produced three chunks
instead of two — the boundary loop used `<=` instead of `<`, generating a
zero-length trailing chunk. Now uses exclusive end indices.

[DIFF-1234](url)
```

### Medium PR — routing change with visual aid

```
Title: feat(caching): route small converter outputs to Bigtable

## TL;DR

Converter cache reads for small features (< 50 kB) hit GCS with per-object
latency — p50 of 45 ms adds up to ~8 minutes per preprocessing job on a
10k-track dataset. `RoutingCacheContext` sends small features to Bigtable
(p50: 3 ms) and keeps large features on GCS.

**Files to review (5, +287 / -34):**

| File | Why |
|---|---|
| `core/utils/caching.py` *(start here)* | New `RoutingCacheContext` — all routing logic lives here. |
| `core/constants.py` | `FeatureSizeHint` enum and Bigtable constants. |
| `converters/base.py` | Converters declare `feature_size_hint`. |
| `tests/.../test_routing_cache.py` *(new)* | 12 tests covering routing, fallback, threshold edge cases. |
| `kubernetes/bigtable/bigtable.yaml` | Column family for converter cache. |

## Why

| | GCS (current) | Bigtable (this PR) |
|---|---|---|
| p50 read latency | 45 ms | 3 ms |
| 10k-track job overhead | ~8 min | ~30 sec |

## Reviewer notes

- **Fallback on Bigtable failure.** Retries once, falls back to GCS, logs warning.
- **Threshold is declared, not measured.** Converters declare hint statically.
- No migration needed: existing GCS entries stay; new writes route by hint.
- **Focus area:** fallback logic in `RoutingCacheContext.write()` — concurrent writes.

> [!IMPORTANT]
> Cache key format unchanged. Existing GCS entries remain valid.

<details>
<summary>Bigtable capacity planning</summary>

Current cache: ~2M entries/day, 95% under 50 kB. Bigtable (3 nodes, SSD)
handles 10K reads/sec at p99 < 10 ms. Headroom: 5x current peak.

</details>

## Links

- [DIFF-5678](url)
- [Bigtable capacity planning doc](url)
```

## External reference

Full worked examples, style tables, and the complete template live in [`PR-EXAMPLES.md`](./PR-EXAMPLES.md) — load when drafting medium/large PRs. This file stays lean.