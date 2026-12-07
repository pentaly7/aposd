---
name: lite
description: Fast path for tiny Go/Java code changes under APOSD — a whole task under 5 changed lines that touches no exported/public API and adds no new type, package or class (typo, constant, one-line bug fix inside a private function, log message). Applies the writing rules without spec or fresh review. Use when aposd:code triage picks lite; switch back to aposd:code if the change grows.
---

# aposd:lite — tiny changes

Plugin root: `<base>/../..`.

Lite skips the spec and the goldfish review. It does **not** skip the writing rules.

## Steps

1. **Confirm it qualifies.** Under 5 changed lines for the whole task, no exported Go identifier or public/protected Java member changed, nothing new at type/package/class level. If any of these fails, stop and return to `aposd:code` triage.
2. **Make the change** following `<root>/references/writing-rules.md`. Especially:
   - The function/method you touch gets an **interface comment** — add it if missing, fix it if your change made it stale. (Comment lines do not count toward the 5-line limit for triage purposes, but they are part of the change.)
   - No new special-case branch if the normal path can cover the case (ch. 6, 10).
   - Follow the file's existing conventions and `.aposd/decisions.md`.
3. **Pin behaviour if it's a bug fix.** If a test can show the bug, write it first and see it fail, then fix. If adding the test would itself push the task past the limit, that's fine — tests are code too, and the Stop hook will ask for a review; accept it.
4. **Self-check** in one breath: precise names? comment describes the abstraction, not the implementation? no pass-through or flag parameter introduced?
5. **Check the counter**: `python3 <root>/scripts/aposd_state.py status`. If it says review is required, run `aposd:review` — the hook counts more reliably than estimates.
6. Tell the user what changed in one or two lines.
