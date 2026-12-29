---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/implement/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it (and its spec, if any) from the issue tracker. In T3 Code use `read_issue` and link the ticket being implemented with `link_issue`. Read any linked spec and state the ticket's title before starting. If the reference is ambiguous, ask.

Load `tdd` where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.

Then load `code-review` to review the work. Commit any fixes on top.
