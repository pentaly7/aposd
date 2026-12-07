---
name: resolve
description: Work through an APOSD merged review report — put judgment calls and conflicts to the user as options (and record answers as project decisions), fix every Critical and High finding, fix Medium/Low when cheap, log the rest as debt, and re-review until no Critical/High remain. Use right after aposd:review produces findings, or when the user says "fix the findings", "address the review", "pay down the debt in this file".
---

# aposd:resolve — act on findings

Plugin root: `<base>/../..`. Input: the latest `merged.md` in `.aposd/reviews/`.

## Order of work

1. **Judgment calls and conflicts first** — they can change what the fixes are.
   - For each `JUDGMENT` item and each conflict the merger listed: show the options with the one-line trade-off each, plus your recommendation marked as such. Use the question tool if available (one question per item, up to four at a time).
   - Before stopping to wait for answers while code changes are pending, run `python3 <root>/scripts/aposd_state.py defer`.
   - If the answer is a general rule (applies beyond this spot), offer to record it: `decision-add --topic … --choice … --why … --scope …`. The answer to an idiom clash from `go-java.md` part B is always worth recording.
2. **Critical and High** — fix all of them. Each fix must itself follow `writing-rules.md`; a fix that introduces a new red flag is not a fix.
3. **Medium and Low** — for each, if `Cost: cheap` holds (inside a file already changed in this task, no public API change, under ~10 lines): fix it. Otherwise log it:
   `python3 <root>/scripts/aposd_state.py debt-add --file <path> --severity <Medium|Low> --source review --concept "<APOSD concept, ch. N>" --summary "<one line>"`
4. **Disagreeing with a finding.** If you believe a finding is wrong (misread code, or contradicts the files in `references/principles/`), do not silently skip it: tell the user the finding, your reason in one line, and let them decide. Never dismiss a finding because it is inconvenient.

## Re-review

- Any Critical/High was fixed → new review round on the **fix diff only**, with the lenses that raised findings plus the obviousness lens (`aposd:review`, "Re-reviews" section; new goldfish).
- Only cheap Medium/Low fixes → re-check by the lens(es) that raised them, on Sonnet at low effort (`aposd:review`, "Re-reviews" section).
- Loop until the latest round has **no Critical or High**.
- **Stuck rule:** if the same finding (same location, same concept) survives 3 fix rounds, stop fixing it and put it to the user as a judgment call: "the reviewers keep flagging X; options: A, B, or accept and log as debt".

## Finish

Run `mark-reviewed` after the last round, then return to `aposd:code` step 3 (report to the user). Close any debt items that this task paid off: `debt-close <ID> --note "fixed in <task>"`.
