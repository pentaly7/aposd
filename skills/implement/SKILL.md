---
name: implement
description: Implement an approved APOSD spec or short plan in Go or Java — comments first, deep modules, errors defined out, characterization tests before touching legacy code, fix and design improvements in separate commits — then hand off to fresh review. Use after aposd:draft is approved, or when the user says "implement the spec/plan", "build it", "go ahead".
---

# aposd:implement — the elephant writes code

Plugin root: `<base>/../..`. Follow `<root>/references/writing-rules.md` throughout; it is the checklist reviewers will apply.

## Preconditions

- `docs/designs/<slug>.md` exists with `Status: Approved`. If not, go back to `aposd:draft`. (Lite tasks don't come here.)
- You have read `.aposd/decisions.md`.

## Steps

0. **Snapshot the starting point**: `python3 <root>/scripts/aposd_state.py task-start`. The review diffs against this snapshot, so it sees exactly this task's changes, committed or not.
1. **Legacy safety net first.** For every existing function whose behaviour you will change or refactor: find the test that covers it. If none, write a characterization test for the current behaviour and run it green. For a bug: write the test that fails because of the bug and run it red. Use the project's test runner (`go test ./...`, `mvn -q test`, `gradle test`) — run only the relevant packages if the suite is slow.
2. **Interfaces first.** Create/modify types and function signatures with their full interface comments exactly as the spec says, before bodies. If reality forces a different interface than the spec, stop and tell the user — the spec must be updated and re-approved, not silently diverged from.
3. **Bodies.** Implement behind the interfaces. Keep depth: no pass-through helpers, no splitting for length, no new error returns the spec didn't decide.
4. **Run the tests** (new + characterization + the bug test, now green). Fix until green. Run `go vet`/compiler checks as applicable.
5. **Improvements around the change** (legacy): apply the cheap ones listed in the plan; anything bigger → `debt-add` with the red flag as concept.
6. **Commits** (when committing is part of the user's workflow): commit the behaviour change first, then the design improvements as a separate commit. If you are not committing, list which hunks belong to which.
7. **Review.** Load `aposd:review` (code mode). Do not tell the reviewer why you made your choices; it should judge the code as a stranger would.
