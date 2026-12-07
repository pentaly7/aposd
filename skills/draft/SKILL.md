---
name: draft
description: Write the APOSD design spec (or a short plan for a legacy bug fix) before any Go/Java code is written — design it twice with the user choosing, interface comments written first, what each module hides, error strategy; saved to docs/designs/ and approved by the user. Runs on Opus when typed as /aposd:draft. Use after aposd:code triage picks the short-plan or full path, after a brainstorm, or whenever the user asks for a design doc, spec, plan or "design this first".
model: opus
effort: high
---

# aposd:draft — spec before code

Plugin root: `<base>/../..`. Read `<root>/references/writing-rules.md`, `<root>/references/principles/10-design-it-twice.md`, `<root>/references/go-java.md` and `.aposd/decisions.md` first.

Two forms. Pick by the triage result from `aposd:code`.

## Short plan (bug fix / small legacy change)

Write `docs/designs/<slug>.md` with:

```markdown
# <title>
Status: Draft   Form: short plan
## Problem
<what is wrong / needed, how it shows up>
## Change
<which functions/files change and how — one bullet each>
## Behaviour pinning
<existing test that covers it, or the characterization test you will write first; the failing test for the bug>
## Around the change
<cheap APOSD improvements you will make in the touched code — each with its red flag — and anything larger you will log as debt instead>
## Commits
<commit 1: fix … / commit 2: design improvements …>
```

Show it to the user and wait for approval. Short plans skip the goldfish spec review (the code review still runs). On approval set `Status: Approved` and go to `aposd:implement`.

## Full spec (new feature / module / public interface)

**Model.** Typed as `/aposd:draft`, this skill runs on Opus — but only for that turn. A plain reply from the user runs on the session model (normally Sonnet). So the spec is written in **two Opus turns**, each ending at a pause:

- **Turn A** — sections 1 and 2, then ask the user to pick a design.
- **Turn B** — sections 3 to 6 for the chosen design, then the spec review and the approval question.

At each pause, end with: "Reply with `/aposd:draft <your answer>` to continue on Opus." When the skill starts with arguments and `docs/designs/<slug>.md` exists with `Status: Draft`, it is a continuation: read the spec, treat the arguments as the user's answer, and carry on from the next section. If the user replies without the command, continue on the session model rather than stalling.

Write `docs/designs/<slug>.md`:

1. **Problem and what matters** — the problem, constraints, out of scope, the few things that matter most (ch. 21). Reference the concept brief if one exists.
2. **Design it twice** (ch. 11) — for each new module and each new or changed public interface, sketch **at least two radically different** designs (not variations of one idea). For each: the interface as the common caller would see it (signatures + interface comments), what it hides, how errors work, rough implementation size. Compare in APOSD terms in a small table: interface simplicity, depth, information hidden, generality, errors callers must handle, fit with existing layers. Give your recommendation and why — then **ask the user to pick** (or combine). Never pick for them.
3. **Chosen design** — per module:
   - Interface comment written in full **before** any implementation detail (ch. 15). If it is hard to write, revisit section 2.
   - The design decisions it hides.
   - Exported/public surface (keep it small; defaults for the common case).
   - Error strategy: what is defined out, masked, aggregated, or crashed on; which errors remain and why the caller needs them (ch. 10).
   - What is general-purpose and where the special-purpose code lives (ch. 6).
4. **Fit with the existing system** — layers this touches, and confirmation that each layer has a different abstraction; any information that would leak across modules and how it is avoided; recorded decisions applied; any new judgment calls (offer options, record answers with `decision-add`).
5. **Test plan** — what is tested at the module interface; characterization tests for legacy code touched.
6. **Implementation order and commits.**

Then:

- Run `aposd:review` in **spec mode** on the file. Then `aposd:resolve` until no Critical/High remain.
- Ask the user to approve. On approval set `Status: Approved` and go to `aposd:implement`.

## Keep it honest

- A spec section that only restates the code-to-be is wasted; specs exist to decide interfaces and hiding.
- If design-it-twice produces two designs that differ only in naming or file layout, you have one design. Try again from a different angle: different module boundary, different owner of the key knowledge, push complexity the other way.
