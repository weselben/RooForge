---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/handoff/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace.

Start the document with the date and time you wrote it, and tell the next agent that every claim was true then but may have moved on: check any state (branches, PRs, issues) before acting on it.

Include a "suggested skills" section in the document, naming which installed skills the next agent should load.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

For a requested T3 thread handoff, read the destination with `t3_thread_read` before reporting on it. Use its returned link verbatim. Use `t3_thread_transfer` only for an explicitly requested context fork or merge, and `t3_thread_handoff` only when the user asks to move this thread to another machine; confirm the destination with `t3_environment_links` and `t3_environment_read`. Do not unlink environments or change environment preferences unless explicitly requested. To send an existing artifact to another thread, prepare it with `t3_attachment_prepare_upload`, send it with `t3_thread_send_attachments`, and discard it with `t3_attachment_discard` if the transfer is not sent. Preserve the handoff document as the artifact.
