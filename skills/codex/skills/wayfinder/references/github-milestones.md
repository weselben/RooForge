# GitHub milestones in Wayfinder

Resolve the GitHub host and `owner/repo` using an explicit GitHub URL, the configured tracker, or the selected T3 project and checked-out repository. Confirm the repository when those sources disagree. In a workspace with several repositories, use the repository that owns the map or issue.

## Select the milestone

1. Use the milestone the user named by URL, repository-local number, or exact title. For an existing map, check its `## Milestone` link and its native GitHub milestone. If the two disagree, report it and confirm the intended scope. If an issue is the entry point, use its native milestone as context unless the user chose another.
2. If there is no milestone association, show relevant open milestones by title, due date, and progress. When the intended milestone remains unclear, keep it as context or ask the user to select one before assigning the map to it. A milestone can contain several efforts and several maps.
3. Refresh the selected milestone and its issues on each relevant run. Preserve an explicit milestone link in the map when writing or updating the map is in scope. Use the title for display and the canonical URL or number for identity.

## Read the data

Use T3 issue tools for issue body, comments, state, labels, assignees, and linked PRs where exposed. Use `gh api` for native GitHub milestones and issue membership. Set `repo` and `host` to the verified repository and GitHub host.

```bash
gh api --hostname "$host" --method GET --paginate "repos/$repo/milestones?state=all&per_page=100" \
  --jq '.[] | {number, title, state, due_on, open_issues, closed_issues, html_url}'
gh api --hostname "$host" --method GET "repos/$repo/milestones/$milestone"
gh api --hostname "$host" --method GET --paginate "repos/$repo/issues?milestone=$milestone&state=all&per_page=100" \
  --jq '.[] | select(.pull_request == null) | {number, title, state, html_url, labels: [.labels[].name], assignees: [.assignees[].login]}'
gh api --hostname "$host" --method GET "repos/$repo/issues/$issue_number" --jq '.milestone'
```

Here `milestone` and `issue_number` are verified positive numeric identifiers. Use the issue/PR URL to resolve references safely. Read specific related PRs with `pull_request_read` when they affect a planning decision. An explicitly requested GitHub Project is a separate scope. Read its items through the configured project interface when available and match them by canonical issue or PR URL. If the authenticated account cannot read a requested resource, report the lookup failure. Keep it distinct from an empty result.

## Use the results

- Show milestone title, URL, due date when present, GitHub's open and closed counts, and relevant open issues. Read a subset of issue bodies as needed for decisions.
- Compare existing issue URLs and native child relationships before creating a decision ticket. Reuse an existing Wayfinder ticket in the selected map. Link ordinary issues or PRs as context unless the user asks to add them to the map. Retain the map's native blockers, assignments, and order for picking the next ticket.
- Pull milestone membership for planning. Changing membership, status, due dates, labels, or project fields is a separate action and follows the requested scope.
