---
name: review
description: Fresh-context APOSD review of Go/Java code or of a design spec — a mechanical scan first, then five goldfish reviewers in parallel (depth and hiding on Opus; errors, comments and obviousness on Sonnet), a merger, and an Opus second opinion on blocking findings from the Sonnet lenses. Use after aposd:implement, in spec mode after aposd:draft, when the Stop hook asks for a review, or whenever the user asks to review, audit, check or critique code or a design against APOSD / Ousterhout.
---

# aposd:review — goldfish review

Plugin root: `<base>/../..`. Agents (namespaced `aposd:<name>`):

| Agent | Model (set in its file) | Job |
|---|---|---|
| `goldfish-depth`, `goldfish-hiding` | Opus, medium effort | Lenses that need cross-module reasoning |
| `goldfish-errors`, `goldfish-comments`, `goldfish-obviousness` | Sonnet, medium effort | Lenses that are closer to checklists |
| `findings-merger` | Sonnet, medium effort | Dedupe, validate, surface conflicts |
| `findings-confirmer` | Opus, medium effort | Second opinion on Critical/High from the Sonnet lenses |

Don't pass a `model` parameter when spawning, except where this skill says so (re-checks): the agent files carry the right model, and a spawn-time model overrides them.

**Why fresh:** a reviewer that has read your reasoning tends to accept it. Goldfish get the artifact and its source material only, so they see what a future maintainer will see. Never paste your rationale, the conversation, or "I did X because Y" into their prompts.

**If you cannot spawn subagents**, stop: tell the user a fresh review is not possible here and do not substitute a self-review. (Exception: the user explicitly says to proceed with a self-review — then label the report "SELF-REVIEW, NOT FRESH".)

## 1. Prepare the input packet

Pick a review folder: `.aposd/reviews/<YYYYMMDD-HHMM>-<slug>/`. `S` below means `python3 <root>/scripts/aposd_state.py`, `SCAN` means `python3 <root>/scripts/aposd_scan.py`; run both from the repository root.

**Code mode** (default):
- `S diff --since task --out <folder>/diff.patch` and `S diff --since task --names --out <folder>/changed-files.txt`. If there is no task snapshot (task-start was skipped) or no git: use `git diff <commit before the task>`, or list the files you changed.
- `SCAN --since task --out <folder>/scan.md`.
- Write `subject.md`: one line saying *what* the change does (e.g. "Fixes nil pointer in invoice total when discount is absent") and whether the code is `new` or `legacy`. No *why*, no design reasoning.
- Note the approved spec path, if any.

**Spec mode**: the spec path is the input. `subject.md` says "spec review" and the spec's title. No scan.

**Baseline mode** (review-only request, or bootstrap): no diff. `changed-files.txt` lists every file of the named package/files; `SCAN --all <files or dirs> --out <folder>/scan.md`; `subject.md` says "baseline review of <package> (<new|legacy>)". After the merge, show the findings and ask the user whether to fix now or log as debt — do not go straight to `resolve`.

## 2. Spawn the five lenses — in parallel, in one turn

Same prompt for each, only the agent differs:

```
Review mode: <code|spec|baseline>
Subject: <path to subject.md>
Diff: <path to diff.patch>                    (code mode)
Changed files: <path to changed-files.txt>    (code and baseline mode)
Scan: <path to scan.md or "none">
Spec: <path or "none">
Recorded decisions: <path to .aposd/decisions.md or "none">
Principles folder: <root>/references/principles/
Go/Java notes: <root>/references/go-java.md
Findings contract: <root>/references/findings-format.md
Repository root: <absolute path>

Read the findings contract first and follow it exactly. Read only the principle files your instructions name. The scan is mechanical and already done: don't re-derive what it lists. You may read any file in the repository to understand callers and context. Report only on your lens.
```

Save each returned report as `<lens>.md` in the review folder (the lenses are read-only and cannot write).

## 3. Merge

Spawn `findings-merger` with the paths of the five reports, the scan, the decisions file, the findings contract, and `<root>/references/principles/20-the-red-flags-list.md` and `21-where-aposd-rejects-clean-code.md`. Save its output as `merged.md`.

## 4. Opus confirms blocking findings from the Sonnet lenses

From `merged.md`, list the Critical and High findings whose `Sources:` include **only** errors (`ERR`), comments (`COM`) or obviousness (`OBV`) lens IDs. Skip:
- findings that also came from depth or hiding (already Opus),
- missing-interface-comment findings that the scan listed (mechanical, not judgment).

If the list is empty, skip this step. Otherwise spawn `findings-confirmer` with the merged report path, the finding IDs, the findings contract, the principle files those findings cite, the decisions file and the repository root. Save as `confirm.md`, then update `merged.md`: apply each DOWNGRADED severity, move REJECTED findings to "Dropped" with the confirmer's reason, and recount the verdict line. If the confirmer "Noticed" something serious, tell the user in one line; don't add it as a finding yourself.

## 5. Record and hand off

- Run `S mark-reviewed` (the round ran, whatever the result). This also snapshots the tree for the next re-review.
- Show the user the merged verdict: counts by severity, and the titles of Critical/High findings and JUDGMENT items. Keep it to a screen; the full report is in the folder.
- Code or spec mode: if there are findings or judgment calls, load `aposd:resolve`. If `Verdict: PASS` with no Medium/Low, the review loop is done.

## Re-reviews (used by resolve) — fix diff only

Re-reviews look only at what changed since the last round, and only with the lenses that need to look again. New goldfish each time — never reuse an agent that has seen a previous round.

- **After Critical/High fixes:** new folder. `S diff --since review` for `diff.patch` and `changed-files.txt`, `SCAN --since review` for `scan.md`. Spawn the lenses that raised **any** finding in the previous round, plus `goldfish-obviousness` always (it catches new problems a fix introduces). Add to their packet: `Previous round: <path to previous merged.md>` and `Re-review: check that the findings from your lens are fixed and that the fix diff adds no new problems in your lens.` Then merge, confirm (step 4) and record as usual.
- **After only cheap Medium/Low fixes:** re-check with the lens(es) that raised them, spawned with `model: "sonnet"` and `effort: "low"` (the fix is small and the question is narrow): same fix-diff packet, plus `Re-check: <finding IDs>`. Save as `<lens>-recheck.md`. No merger needed. Run `S mark-reviewed` after.

The loop ends as before: the latest round has no Critical or High findings.
