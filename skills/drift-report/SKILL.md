---
name: drift-report
description: Check whether Go/Java code still matches its approved APOSD design docs in docs/designs/ — interfaces changed, hidden knowledge now leaking, modules grown shallow, error strategy abandoned — using a fresh reviewer per doc. Use when the user asks for a drift report, "does the code still match the design", "are the docs stale", or before starting work on a module with an old spec.
---

# aposd:drift-report — design vs. code

Plugin root: `<base>/../..`.

## Steps

1. List `docs/designs/*.md` with `Status: Approved` (or the paths the user gave). Skip concept briefs.
2. For each doc, spawn a fresh **general-purpose** subagent (no conversation context) with `model: "sonnet"` and `effort: "medium"`, and this prompt:
   ```
   Compare this approved design to the current code.
   Design: <path>
   Repository root: <abs path>
   Principles folder: <root>/references/principles/ (index: <root>/references/principles.md)
   Report, for each module in the design: (1) interface drift — exported/public signatures or documented behaviour that no longer match, (2) hiding drift — knowledge the design assigned to one module now appearing in others (information leakage, ch. 5), (3) depth drift — layers or wrappers added that the design did not have (pass-through, shallow, ch. 4/7), (4) error drift — new error paths the design defined out (ch. 10), (5) comment drift — interface comments that disagree with the design or the code.
   For each item: where (path:line and design section), what differs, and whether the code or the doc should change, citing APOSD. End with a one-line verdict: IN SYNC / MINOR DRIFT / MAJOR DRIFT.
   ```
   Run them in parallel.
3. Collect results into `.aposd/reviews/<date>-drift/report.md` with a summary table: doc, verdict, item count.
4. For each item ask the user (in batches): update the doc, fix the code (becomes an `aposd:code` task), or log as debt (`debt-add --source drift`).
