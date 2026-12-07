---
name: hotfix
description: Emergency escape hatch — make a minimal Go/Java fix for a production problem without spec or goldfish review, and record the skipped design work as debt to be paid later. Only when the user explicitly runs /aposd:hotfix.
disable-model-invocation: true
---

# aposd:hotfix — escape hatch

Plugin root: `<base>/../..`.

APOSD calls shortcuts like this tactical programming. They are sometimes necessary; the cost is paid by recording them honestly so they get cleaned up.

## Steps

1. Run `python3 <root>/scripts/aposd_state.py hotfix-start`. This lets the Stop hook pass without review while the hotfix is open.
2. Ask the user (briefly, if not already clear) what is broken and how it shows up.
3. Make the **smallest fix that safely stops the problem**. Still:
   - add/repair the interface comment on the function you touch (it costs seconds and it's what the next reader needs);
   - write a regression test if one can be written in a few minutes; otherwise say so.
4. Log the debt — at least one entry, plus one per shortcut you knowingly took:
   `python3 <root>/scripts/aposd_state.py debt-add --file <path> --severity High --source hotfix --concept "Tactical programming, ch. 3" --summary "Hotfix: <what was done>; needs spec + review"`
   Add entries for specific red flags you introduced (special-case branch, flag parameter, duplicated logic) with their concept and severity.
5. Run `python3 <root>/scripts/aposd_state.py hotfix-end`.
6. Tell the user: the fix, the debt IDs, and that the next session will remind them. Suggest running `/aposd:code` on the debt when the fire is out.
