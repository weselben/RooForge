---
name: git-issue-tracker
description: Use the configured tracker for issue creation, reads, comments, state, and Wayfinder relationships. Prefer T3 Code for supported tracker operations.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/git-issue-tracker/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Issue tracker

This skill is the **tracker integration point** for any workflow that needs to talk to the repo's issue tracker (wayfinder, triaging, etc.). Use the project's configured T3 Code tracker. Use the forge-specific interface for operations T3 does not expose and keep the Wayfinder relationships native when supported.

The GitHub operations below are adapted from [mattpocock/skills — issue-tracker-github.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md), with endpoint details verified against the live API.

## T3 Code operations

| Operation | Tool |
|---|---|
| Create a ticket or map | `create_issue` with the project's `projectId`, body, labels, and assignees as needed |
| Read an issue or its available states | `read_issue` with `url` or `key` |
| Find issues | `list_issues` with `query` and `state`. Continue with the returned `nextCursors` |
| Link an issue this thread takes on or files | `link_issue` using the issue URL |
| Inspect issues already attached to this thread | `list_thread_issues` |
| Comment or add an authorized resolution note | `comment_on_issue`. Use the configured audience. A public Jira Service Management reply requires an explicit request |
| Close or reopen | `set_issue_state` with a state returned by `read_issue` |

Create, claim, close, and post comments only within the authorized tracker scope. A T3 thread link is separate from tracker relationships. For body edits, label management, claim of existing issues, native sub-issues, and dependency edges, use the configured tracker's interface if the available T3 tools lack the operation. For GitHub, use the commands below.

## GitHub CLI fallback and relationship operations

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies (backticks in inline `--body` strings get eaten by shell expansion).
- **Update an issue body**: read the latest issue body and preserve concurrent additions. Pass the revised body to `gh issue edit <number> --body-file <path>`.
- **Read an issue**: `gh issue view <number> --comments`.
- **List issues**: `gh issue list --state open` with `--label` filters as needed.
- **Comment**: `gh issue comment <number> --body "..."`.
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."` (create labels first with `gh label create` — editing with a nonexistent label fails).
- **Close**: `gh issue close <number> --comment "..."`.
- **Numeric database id**: several endpoints below need the issue's database id, _not_ its `#number` or `node_id`: `gh api repos/<owner>/<repo>/issues/<number> --jq .id`.

## When a skill says "publish to the issue tracker"

Use `create_issue`. If the T3 issue tools cannot reach the configured tracker, use the tracker's own interface.

## When a skill says "fetch the relevant ticket"

Use `read_issue`. Use the configured tracker interface if necessary.

## Wayfinding operations

Used by the wayfinder skill. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Destination / Notes / Decisions-so-far / Fog body. Use `create_issue` with the `wayfinder:map` label.

- **Child ticket**: an issue linked to the map as a **native GitHub sub-issue** — do this, don't just mention `#1` in the body:

  ```bash
  gh api repos/<owner>/<repo>/issues/<map-number>/sub_issues \
    -F sub_issue_id=<child-database-id>
  ```

  The map's children are then queryable via `gh api --paginate repos/<owner>/<repo>/issues/<map-number>/sub_issues --jq '.[].number'` and render as sub-issues in the GitHub UI. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`/`domain-modeling`). Once claimed, the ticket is assigned to the driving dev.

- **Blocking**: GitHub's **native issue dependencies** — the canonical, UI-visible representation:

  ```bash
  gh api --method POST repos/<owner>/<repo>/issues/<blocked-number>/dependencies/blocked_by \
    -F issue_id=<blocker-database-id>
  ```

  Read a ticket's blockers via `gh api --paginate repos/<owner>/<repo>/issues/<number>/dependencies/blocked_by --jq '.[].number'` (and the reverse via `.../dependencies/blocking`). Prefer these dedicated endpoints over the `issue_dependencies_summary` field on the issue object, which can lag right after a write. A ticket is unblocked when every blocker is closed.

- **Frontier query**: list the map's open children via the sub-issues endpoint above, drop any with an open blocker (from `dependencies/blocked_by`) or an assignee; first in map order wins.

- **Claim**: `gh issue edit <number> --add-assignee @me` — the session's first write.

- **Resolve**: use `comment_on_issue` and `set_issue_state` to record the answer and close the ticket, then append a context pointer (gist + link) to the map's Decisions-so-far.

## GitHub milestones

For milestone discovery, membership, and linked work in Wayfinder, follow the [GitHub milestone reference](../wayfinder/references/github-milestones.md). T3 issue tools handle the supported issue operations. Use GitHub's API for the native milestone fields.

## Branch association (map ↔ `feat/*` branch)

A wayfinder map may have a `feat/*` branch that lives across the whole effort. The convention is:

1. **Default name**: derived from the map issue's title slug — `feat/<slug>` (lowercased, hyphenated). For map title `"Auth JWT refactor"` → `feat/auth-jwt-refactor`. forge-flow's step 2 uses this rule to name the branch on first cut.
2. **Optional explicit pointer**: the map issue body may carry a `## Feat branch` heading with the explicit branch name, overriding the default slug derivation. Example:
   ```markdown
   ## Feat branch
   feat/auth-jwt-refactor
   ```
3. **Query** — to find an existing branch for a given map issue:
   - First read the map body and look for the `## Feat branch` heading; if present, treat that as authoritative.
   - Else compute the slug from the map title and look up `git branch -a --list "feat/<slug>*"`. The first matching branch (local, then remote-tracking) is the one to reuse.
   - Else use `pull_request_list` for open PRs and match `headBranch` exactly. Check subsequent pages if needed. Use `gh pr list --head "feat/<slug>" --state open` when T3 PR lookup is unavailable.

The slug-derived name is the association. The explicit pointer exists for cases where the branch was renamed or doesn't follow the default naming rule.
