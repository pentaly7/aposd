# Project files and the state script

Files the plugin keeps inside the user's repository, and the one script that reads and writes the machine-readable ones. Always change the ledger and decisions through the script so their format stays parseable by the hooks.

## Files in the user's repo

| Path | What | Commit it? |
|---|---|---|
| `.aposd/decisions.md` | Recorded answers to judgment calls (idiom clashes, conventions). Read before every draft and review. | Yes |
| `.aposd/debt.md` | Debt ledger: skipped reviews, hotfix shortcuts, Medium/Low findings not fixed. | Yes |
| `.aposd/reviews/` | Merged review reports, one file per review round. | Optional |
| `.aposd/config.json` | Optional overrides: `{"extensions": [".go", ".java"], "small_change_lines": 5, "comment_rule_tests": false}`. `comment_rule_tests: true` makes the interface-comment rule apply to test code too. | Yes |
| `.aposd/state/` | Change counter and session flags used by hooks. Created with its own `.gitignore`. | No |
| `docs/designs/<slug>.md` | Specs. Header line `Status: Draft` or `Status: Approved`. | Yes |
| `docs/designs/concepts/<slug>.md` | Concept briefs from brainstorm. | Yes |
| `docs/designs/system-map.md` | Bootstrap output for a legacy codebase. | Yes |

## The state script

Path: `scripts/aposd_state.py` at the plugin root (two levels above any skill's base directory: `<skill base>/../../scripts/aposd_state.py`). Run it from the repository root with `python3`.

| Command | When |
|---|---|
| `status` | Show pending changed lines, whether a public API changed, hotfix/defer flags. Use for triage and before finishing. |
| `task-start` | At the start of every non-lite task, before the first edit. Snapshots the working tree so the review sees exactly this task's changes. |
| `mark-reviewed` | Right after a review round has run (pass or not). Resets the change counter and snapshots the tree, so the next re-review can look at the fix diff only. |
| `diff --since task\|review [--names] [--out FILE]` | The task's whole change, or only what changed since the last review round. Works for committed and uncommitted changes alike. |
| `defer` | Only when you must stop to ask the user a judgment-call question while changes are pending review. Lets that one stop through; cleared by the next edit. |
| `hotfix-start` / `hotfix-end` | Only inside the hotfix skill. |
| `debt-add --file F --severity S --source SRC --concept C --summary TEXT` | Log debt. SRC is one of `review`, `hotfix`, `bootstrap`, `drift`, `auto`. |
| `debt-list [--file F] [--all]` | Open items (optionally for one file; `--all` includes closed). |
| `debt-close ID [--note TEXT]` | Mark paid. |
| `decision-add --topic T --choice C --why W [--scope S]` | Record a judgment-call answer. |
| `decision-list` | Print recorded decisions. |

Hook-only commands (`track`, `session-start`, `stop-gate`) read the hook JSON from stdin; skills never call them.

## The scan script

Path: `scripts/aposd_scan.py`. Mechanical checks that need no judgment, so no model spends tokens on them: declarations the change touches, which of them lack an interface comment, exported/public API changes, new Go packages without a package comment.

| Command | When |
|---|---|
| `aposd_scan.py --since task --out <review folder>/scan.md` | Code review, first round |
| `aposd_scan.py --since review --out <review folder>/scan.md` | Narrowed re-review |
| `aposd_scan.py --all <files or dirs> --out <review folder>/scan.md` | Baseline review |

It is a heuristic (regex, not a parser) that errs towards reporting; the comments lens confirms its list.
