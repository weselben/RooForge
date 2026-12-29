---
name: prototype
description: Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/prototype/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Prototype

A prototype is **throwaway code that answers a question**. The question decides the shape.

## Pick a branch

Identify which question is being answered, using the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?"** → read [LOGIC.md](LOGIC.md).
- **"What should this look like?"** → read [UI.md](UI.md).

The two branches produce very different artifacts, so getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

## Rules that apply to both

1. **Throwaway from day one, and clearly marked as such.** Locate the prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. For throwaway UI routes, obey whatever routing convention the project already uses; don't invent a new top-level structure.
2. **Trivial to run.** A UI prototype starts from one command in the project's task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. A logic demo is a single HTML file the user double-clicks. Either way, no thinking required to start it.
3. **No persistence by default.** State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on. If the question explicitly involves a database, hit a scratch DB or a local file with a clear "PROTOTYPE, wipe me" name.
4. **Skip the polish.** No tests, no error handling beyond what makes the prototype _runnable_, no abstractions. The point is to learn something fast.
5. **Surface the state.** After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.
6. **Capture it when done.** Fold any validated decision into the real code, then capture the prototype itself as a **primary source**: commit it to a throwaway branch, out of main, and leave a context pointer to that branch on the implementation issue. Capture the answer too (the verdict and the question it settled) in the issue or a commit. The main branch keeps only the validated decision.

In T3 Code, show a self-contained HTML prototype using `html_preview` followed by `html_render`. If the user asks for browser work on the app or a tab, start with `preview_status` and use the shared preview tools; when they ask for a recording, start `preview_recording_start` before interactions and stop `preview_recording_stop` afterward. Close preview tabs opened for this check with `t3_preview_close` when finished. Keep the requested prototype file or route.


## Handoff to Elephant-Goldfish Model

When a prototype is part of an EGM design, record the question, artifact path, observed outcome, and remaining uncertainty in the existing concept brief or design draft. Keep observations traceable to the prototype and record a decision only after the user confirms it. Use the brief and prototype verdict as inputs to `egm:egm-draft` when the user asks for a specification. For an independent design review, use `egm:egm-review` on the draft and include the prototype evidence as explicitly selected reading when relevant. Discover these skills through the installed EGM plugin. For a prototype outside an EGM workflow, the artifact and its verdict are sufficient.
