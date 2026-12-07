---
name: brainstorm
description: Explore and stress-test a new feature or module idea under APOSD before any spec is written — clarify the problem, find what must be hidden, surface unknown unknowns, and have a fresh goldfish challenger attack the idea; ends with a concept brief in docs/designs/concepts/. Runs on Opus when typed as /aposd:brainstorm. Use when the user has a vague idea ("I want to add…", "thinking about…", "how should we structure…") for Go/Java code, or when aposd:code finds the requirements too unclear to draft.
model: opus
effort: high
---

# aposd:brainstorm — concept brief

Plugin root: `<base>/../..`.

Goal: agree a direction cheaply, before the spec. Output: `docs/designs/concepts/<slug>.md`.

**Model.** Typed as `/aposd:brainstorm`, this runs on Opus for that turn only. Do steps 1–5 in as few turns as you can; when you need the user's answers, end with "Reply with `/aposd:brainstorm <your answers>` to continue on Opus." A run that starts with arguments while a brief with `Status: Draft` exists is a continuation.

## Steps

1. **Understand the problem, not the solution.** Ask the user, a few questions at a time: what problem, for whom, what must be true when done, what is out of scope, what existing modules it touches. Read those modules.
2. **Find what matters** (ch. 21): the 2–4 things this feature is really about. Everything else is detail.
3. **Find the knowledge to hide** (ch. 5): which design decisions (formats, protocols, policies, algorithms) will exist, and which single module should own each.
4. **Sketch two or three radically different directions** at the level of "which modules, what each hides, what the common call looks like" (ch. 11). Not code.
5. **Fresh challenge.** Write the problem statement and the directions to `docs/designs/concepts/<slug>.md` (Status: Draft). Spawn the `goldfish-challenger` agent with only: the brief's path, `.aposd/decisions.md` path, and paths of the existing modules involved. Pass no rationale from this conversation — the point is a reader without your assumptions.
6. **Show the user** the challenger's questions and objections next to your directions. Let them pick or combine. Judgment calls go to the user as options.
7. **Finish the brief**: chosen direction, why, what each module hides, open questions, out of scope. Set `Status: Agreed`. Hand off to `aposd:draft`.

Keep the brief under a page. It is a decision record, not a spec.
