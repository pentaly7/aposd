---
name: review
description: Fresh-context APOSD review of Go/Java code or of a design spec — five goldfish reviewers in parallel (depth, information hiding, errors, comments & names, obviousness & consistency), none of which has seen the conversation, then a merger that dedupes and surfaces real conflicts as options. Use after aposd:implement, in spec mode after aposd:draft, when the Stop hook asks for a review, or whenever the user asks to review, audit, check or critique code or a design against APOSD / Ousterhout.
---

# aposd:review — goldfish review

Plugin root: `<base>/../..`. Agents: `goldfish-depth`, `goldfish-hiding`, `goldfish-errors`, `goldfish-comments`, `goldfish-obviousness`, `findings-merger` (namespaced `aposd:<name>` in the agent list).

**Why fresh:** a reviewer that has read your reasoning tends to accept it. Goldfish get the artifact and its source material only, so they see what a future maintainer will see. Never paste your rationale, the conversation, or "I did X because Y" into their prompts.

**If you cannot spawn subagents**, stop: tell the user a fresh review is not possible here and do not substitute a self-review. (Exception: the user explicitly says to proceed with a self-review — then label the report "SELF-REVIEW, NOT FRESH".)

## 1. Prepare the input packet

Pick a review folder: `.aposd/reviews/<YYYYMMDD-HHMM>-<slug>/`.

**Code mode** (default):
- Find the task's change: uncommitted changes plus commits made during this task. With git: `git diff <base>` where `<base>` is the commit before the task started (if unknown, `git diff HEAD` plus the commits you made this session). Without git: the list of files you created or changed.
- Save `diff.patch` and `changed-files.txt` (one path per line; new files marked `NEW`) in the review folder.
- Write `subject.md`: one line saying *what* the change does (e.g. "Fixes nil pointer in invoice total when discount is absent") and whether the code is `new` or `legacy`. No *why*, no design reasoning.
- Note the approved spec path, if any.

**Spec mode**: the spec path is the input. `subject.md` says "spec review" and the spec's title.

**Baseline mode** (review-only request, or bootstrap): no diff. `changed-files.txt` lists every file of the named package/files, all marked `NEW`; `subject.md` says "baseline review of <package> (<new|legacy>)". Reviewers apply the baseline scope rule in the findings contract. After the merge, show the findings and ask the user whether to fix now or log as debt — do not go straight to `resolve`.

## 2. Spawn the five lenses — in parallel, in one turn

Same prompt for each, only the agent differs:

```
Review mode: <code|spec|baseline>
Subject: <path to subject.md>
Diff: <path to diff.patch>            (code mode)
Changed files: <path to changed-files.txt>   (code mode)
Spec: <path or "none">
Recorded decisions: <path to .aposd/decisions.md or "none">
Principles: <root>/references/principles.md
Go/Java notes: <root>/references/go-java.md
Findings contract: <root>/references/findings-format.md
Repository root: <absolute path>

Read the findings contract first and follow it exactly. You may read any file in the repository to understand callers and context. Report only on your lens.
```

Save each returned report as `<lens>.md` in the review folder (the lenses are read-only and cannot write).

## 3. Merge

Spawn `findings-merger` with the paths of the five reports, the decisions file, and the findings contract. Save its output as `merged.md`.

## 4. Record and hand off

- Run `python3 <root>/scripts/aposd_state.py mark-reviewed` (the round ran, whatever the result).
- Show the user the merged verdict: counts by severity, and the titles of Critical/High findings and JUDGMENT items. Keep it to a screen; the full report is in the folder.
- If there are findings or judgment calls, load `aposd:resolve`. If `Verdict: PASS` with no Medium/Low, the review loop is done.

## Re-check (used by resolve)

After cheap Medium/Low fixes, re-check with only the lens(es) that raised them: same packet, plus `Re-check: <finding IDs>`, with the new diff. Save as `<lens>-recheck.md`. Run `mark-reviewed` after.

After Critical/High fixes, run a **full** new round (all five lenses, new folder). New goldfish each time — never reuse an agent that has seen the previous round.
