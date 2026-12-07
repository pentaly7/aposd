# aposd plugin — design record

Decisions agreed with the owner on 2026-12-05. Change this file when a decision changes, so the plugin and its reasons stay together.

## Purpose

Keep code that Claude generates or changes — in a new Go/Java app and a legacy Go/Java app — to *A Philosophy of Software Design*, 2nd edition (APOSD). APOSD is the only authority. Rules that exist only in *Clean Code* (tiny functions, "comments are a failure", etc.) are never applied and are pushed back against.

## Decisions

| # | Topic | Decision |
|---|-------|----------|
| 1 | What gets fresh review | Both the spec (before code) and the generated code. |
| 2 | Existing APOSD skills | Replaced. Built from scratch; disable the old ones after installing. |
| 3 | Judgment calls | Tell the user and give options. Never pick silently. |
| 4 | Legacy code | Improve a little around the code being touched (not leave-alone, not whole-module). |
| 5 | Small changes | A task that changes fewer than 5 lines and no exported/public API skips review. Counted per task, not per edit. Any exported/public API change is always reviewed. |
| 6 | Source of truth | 2nd edition, from Claude's knowledge, written down once in `references/principles/` (one file per topic; index in `references/principles.md`) and checked by the owner against the book. |
| 7 | Evals | Invented Go/Java examples, one APOSD concept each, plus negative cases that must pass. |
| 8 | Stack | Go and Java. Single developer. Claude Code only. |
| 9 | Idiom vs APOSD clashes | Asked once, saved to `.aposd/decisions.md`, not asked again. |
| 10 | Review loop end | When no Critical or High findings remain. |
| 11 | Spec first | Yes, including legacy bug fixes over the small-change limit (short plan form). |
| 12 | Comments | Interface comment on every method/function that is touched. |
| 13 | Legacy safety | No tests → write a test that pins current behaviour first. Design improvements in a separate commit from the fix. |
| 14 | Relation to EGM | Own plugin; copies EGM's ideas (elephant drafts, goldfish review with fresh context), none of its files. |
| 15 | Reviewers | One fresh reviewer per lens: depth, information hiding, errors, comments & names, obviousness & consistency. |
| 16 | Conflicting findings | A merger agent combines the lens reports and shows only real conflicts, as options. |
| 17 | Medium/Low findings | Fix when cheap (inside a file already changed, no public API, under ~10 lines), re-checked by the lens that flagged it. Otherwise logged as debt. |
| 18 | Escape hatch | `/aposd:hotfix`, explicit command only. Skipped work goes to the debt ledger. |
| 19 | Debt reminders | At session start, and when a file with open debt is edited. Debt never blocks work. |
| 20 | Design it twice | Always for a new module or public interface; user picks. |
| 21 | Skills | brainstorm, draft, implement, review, resolve, lite, bootstrap, drift-report, hotfix, plus `code` as the entry point. |

## Model routing and cost (2026-12-07, Pro plan)

| # | Topic | Decision |
|---|-------|----------|
| 22 | Main session | Sonnet, high effort. Opus is spent only where judgment pays. |
| 23 | Design turns | `/aposd:draft` and `/aposd:brainstorm` run on Opus (skill `model: opus`), which applies only to turns the user types; the full spec is written in two Opus turns (alternatives → choice; chosen design → approval). |
| 24 | Reviewers | Depth and hiding on Opus (medium); errors, comments, obviousness and merger on Sonnet (medium); challenger Opus (high). |
| 25 | Sonnet finds, Opus confirms | Critical/High findings raised only by Sonnet lenses get a second opinion from `findings-confirmer` (Opus) before they block. Scan-backed missing-comment findings skip it. |
| 26 | Re-review scope | Replaces decision 10's "full round": after Critical/High fixes, re-review the fix diff only, with the lenses that raised findings plus obviousness. Cheap-fix re-checks on Sonnet, low effort. |
| 27 | Mechanical checks | `scripts/aposd_scan.py` lists touched declarations, missing interface comments and API changes, so no model spends tokens on them. |
| 28 | Reference slicing | `references/principles/` has one file per topic; each reviewer reads only its own. |
| 29 | Bootstrap and drift | Mapping and drift checks on Sonnet; bootstrap assesses one module at a time and asks before the next. |

## Choices made while building (not discussed; change if wrong)

- Short bug-fix plans are approved by the user directly; only full specs get a goldfish spec review. The code review still runs for both.
- A finding that comes back unchanged after 3 fix rounds is treated as a judgment call and put to the user, so the loop cannot run forever.
- If Claude stops with unreviewed changes twice in a row, the Stop hook lets it stop but writes an "unreviewed change" debt entry, rather than trapping the session.
- Hooks are Python 3 scripts.
- The interface-comment rule exempts test code by default (`comment_rule_tests: false` in `.aposd/config.json`); set it to true to include tests.
- The full spec used to pause after every section; it now pauses twice (after the alternatives, and for approval), because each pause costs a turn and only typed `/aposd:draft` turns run on Opus.

## How the pieces fit

```
user task ─► code (triage)
               ├─ /aposd:hotfix ─► hotfix ─► debt ledger
               ├─ < 5 lines, no API ─► lite
               └─ otherwise ─► [brainstorm] ─► draft ─► (spec review) ─► user approves
                                  ─► implement ─► review ─► resolve ─┐
                                                   ▲                 │ Critical/High left
                                                   └─────────────────┘
hooks: SessionStart = debt/decisions summary · PostToolUse = change counter + debt nudge · Stop = review gate
```
