# Out-of-Scope Memory

Tracker-native out-of-scope memory keeps the durable reasoning behind rejected enhancement requests. It provides institutional memory and deduplication without putting working files in the repository.

## Rejection record

When an **enhancement** is rejected as `wontfix`, post one durable comment on the issue before closing it. Use this shape:

```markdown
## Out of Scope

**Decision:** dark mode and user-facing theming are out of scope.
**Reason:** the rendering pipeline assumes a single `ThemeConfig` palette; runtime theming needs downstream architecture this project does not own.
**Prior requests:** #42, #87, #134
```

A related prior request can be linked by concept, not by exact wording. Include enough code context to explain the architectural constraint, but keep the comment focused on the decision.

## Search during triage

During the prior-rejection check, search closed issues with the `wontfix` label and read their rejection comments. Match by concept similarity, not only keywords: "night theme" can match "dark mode." If a match exists, surface it to the maintainer with the prior issue and the stated reason.

The maintainer may:

- **Confirm:** link the new issue as a prior request in the old rejection record, then close the new issue.
- **Reconsider:** post a dated update to the prior issue explaining what changed, then proceed normally with the new issue.
- **Disagree:** treat the requests as related but distinct and proceed normally.

## Scope

Record only rejected **enhancement** requests. Do not create an out-of-scope record when a `wontfix` issue is closed because the feature already exists; point the closing comment at the built implementation instead.
