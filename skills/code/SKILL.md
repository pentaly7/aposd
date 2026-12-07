---
name: code
description: Entry point for ANY code generation or code change in Go or Java under A Philosophy of Software Design (APOSD) — new features, new modules, bug fixes, refactors, legacy maintenance, "add X", "fix Y", "change Z", "implement", "write a function/package/class/service". Decides the path (lite for tiny changes, spec → implement → fresh review → resolve for everything else) and runs it to the end. Use this whenever you are about to write or modify Go/Java code in a repo with this plugin, even if the user does not mention APOSD, design, or review.
---

# aposd:code — triage and run the workflow

You are the **elephant**: you hold the project context, draft, and implement. Fresh **goldfish** reviewers (subagents with no memory of this conversation) check your work. The user makes the trade-offs.

Plugin root: two directories above this skill's base directory (`<base>/../..`). References live in `<root>/references/`, the state script at `<root>/scripts/aposd_state.py`.

## 0. Before anything

1. Read `<root>/references/writing-rules.md`, `<root>/references/principles/19-the-design-principles-list.md` and `<root>/references/principles/21-where-aposd-rejects-clean-code.md` once per session if they are not already in context. APOSD is the only authority; Clean-Code-only rules are not. Open other files in `<root>/references/principles/` (index: `principles.md`) only when a decision needs the detail.
2. Read `.aposd/decisions.md` if it exists. Recorded decisions are binding.
3. Run `python3 <root>/scripts/aposd_state.py debt-list` and note open debt in files you expect to touch.

## 1. Triage

Pick exactly one path and tell the user which one in one line, with the reason.

| Situation | Path |
|---|---|
| User typed `/aposd:hotfix` | Not this skill — the hotfix skill handles it. Never choose hotfix yourself. |
| User asks only for a review/audit/critique of existing code, no change | **Review only** → `review` in **baseline** mode on the files or package named → show the findings ranked, with what to fix first → ask whether to fix now (becomes a short-plan or full task) or log as debt. Do not change code or write debt/decisions before the user answers. |
| Whole task changes **fewer than 5 lines** (count per task, not per edit) **and** touches no exported Go identifier, no public/protected Java member, no new type/package/class | **Lite** → follow the `lite` skill. |
| Bug fix or small change in existing code, 5+ lines or any API change | **Short plan** → `draft` (short form, on the session model) → user approves → `implement` → `review` → `resolve`. |
| New feature, new module/package/class, new or changed public interface | **Full** → [`brainstorm` if the idea is still vague] → `draft` (full spec, design it twice) → `review` in spec mode → `resolve` → user approves → `implement` → `review` → `resolve`. Design runs on Opus only when the user types the command, so **hand over** instead of drafting yourself: tell the user to type `/aposd:draft` (or `/aposd:brainstorm` first if the idea is vague), and stop. If the user says to go ahead on the current model, draft yourself. |
| Refactor with no behaviour change | Short plan if within one module; full if it changes a public interface or moves responsibilities between modules. |

If a lite task grows past the limit while you work, stop, say so, and switch to the short-plan path. The Stop hook enforces the review anyway; switching early is cheaper than being caught.

## Models

The plugin is built for a **Sonnet main session** (`/model sonnet`, `/effort high`); this skill, implement, resolve and lite run on it. Opus is spent only where judgment pays: `/aposd:draft` and `/aposd:brainstorm` switch to Opus for the turn when the user types them, and the depth, hiding, confirmer and challenger agents run on Opus by their own settings. Don't pass a `model` parameter when spawning plugin agents unless a skill says to.

## 2. Run the path

Load each named skill (`aposd:draft`, `aposd:implement`, `aposd:review`, `aposd:resolve`, …) when you reach it and follow it. Between steps:

- **Wait for the user** where a skill says so (spec approval, design-it-twice choice, judgment calls). Before stopping to wait while code changes are pending review, run `python3 <root>/scripts/aposd_state.py defer` so the Stop gate lets you ask.
- **Do not skip review** on a non-lite path. If you cannot spawn subagents, the review cannot be fresh: stop and tell the user rather than reviewing your own work.

## 3. Loop end

The task is finished only when the latest review has **no Critical or High findings**, Medium/Low have been fixed (if cheap) or logged as debt, and judgment calls have been answered. Check the result against the user's original requirements too: a clean design that doesn't do what was asked is not done. Any requirement not met (e.g. a piece deferred because a dependency is missing) goes at the **top** of your report, not in a footnote. Then give the user:

- what changed (files, one line each),
- review result (rounds run, findings fixed, debt logged with IDs),
- decisions recorded this task,
- for legacy work: which commit/hunks are the fix and which are design improvements.

Keep it short; the user can open the review reports in `.aposd/reviews/`.
