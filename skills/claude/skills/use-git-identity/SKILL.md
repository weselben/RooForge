---
name: use-git-identity
description: Check the effective Git author and committer before writing history. Change identity only when requested.
source: https://raw.githubusercontent.com/weselben/Rooforge/main/skills/use-git-identity/SKILL.md
license: Apache-2.0 (RooForge) — LICENSE

---

# Use Git Identity

Keep the target checkout's effective Git identity unless the user asks to change it. Check it before writing history:

```bash
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

If Git reports a missing identity, use the user's configured project identity. Ask for the Git name and email if they cannot be determined. Do not copy upstream maintainers' identities.

In T3 Code, the authenticated forge account is separate from the Git author and committer. Use `request_secret` if a forge login needs a credential only the user can supply.

## Preferred GitHub identity

When the user asks for GitHub work as their preferred identity, verify `gh api user -q .login` returns `weselben`. Use this Git identity:

```
user.name = weselben
user.email = bengottwaldi04@gmail.com
```

Do not replace a checkout's existing identity unless the user requests it.

## Apply an authorized change

Set the requested values on this repository only. For a one-off commit, use `git -c user.name="..." -c user.email="..." commit`. Verify the author and committer after the commit. Amend or force-push only if the user requested the history rewrite.
