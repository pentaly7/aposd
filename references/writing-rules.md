# Writing rules for the elephant (code generation)

What Claude does while writing or changing Go/Java code under this plugin. These rules turn the files in `principles/` into habits at the keyboard. Reviewers check the same things afterwards, so following them now saves a fix round later.

## Before writing a module or function

1. **Write the interface comment first** (ch. 15). For a type: what abstraction it provides and what it hides. For a function: what it does for the caller, each parameter's meaning (units, ranges, nil/empty meaning), return value, side effects, error conditions, ordering constraints. If the comment is hard to write or keeps growing, stop: the design is wrong (red flag Hard to Describe). Revisit the design, not the comment.
2. **Name it precisely** (ch. 14). If no precise name comes, that's red flag Hard to Pick Name — reconsider what the thing is.
3. **Check the interface against the common case** (ch. 4): can the most common caller use it with no options, no flags, no setup? Give defaults; make zero values useful in Go.
4. **Ask what it hides** (ch. 5). Write down (to yourself) the design decisions this module owns. If it owns none, it is shallow — merge it into its caller or callee.

## While writing

- **Depth over count.** Prefer one deeper function/type to several thin ones. Do not split a method because it is long; split only when a piece is a clean, independently understandable abstraction (ch. 9).
- **No pass-throughs** (ch. 7). If a method just forwards with the same signature, remove the layer or give it real work.
- **No temporal decomposition** (ch. 5). Group code by the knowledge it shares (e.g. one module owns a file format for both reading and writing), not by the order operations run.
- **Errors**: before adding an error return or exception, try in order: define it out (change semantics), mask it lower down, aggregate it higher up, crash if it's an unrecoverable invariant break. Add the error only when the caller truly needs to act on it, and document it in the interface comment (ch. 10).
- **Special cases**: design the normal path to cover edges (empty ranges, zero values) instead of `if` branches for each (ch. 6, 10).
- **General vs special**: keep use-case-specific code at the top (callers) or bottom (drivers); keep the middle general (ch. 6).
- **Implementation comments** for non-obvious blocks: say *what* at a higher level and *why*; never narrate the code (ch. 13).
- **Named types over generic containers**; no `map[string]interface{}`/`Pair<A,B>` crossing a module boundary (ch. 18).
- **Consistency**: follow the conventions already in the file/package and every decision in `.aposd/decisions.md` (ch. 17).
- **Never apply a Clean-Code-only rule** (see `principles/21-where-aposd-rejects-clean-code.md`).

## Touching existing (legacy) code

- **Pin behaviour first.** If the code you are about to change has no test covering the behaviour, write a test that captures current behaviour, run it, confirm it passes, then change the code. For a bug fix, also write a test that fails because of the bug, before fixing (the book's one endorsed test-first case).
- **Interface comment on every method/function you touch** — added if missing, corrected if stale.
- **Improve a little around the change** (owner's rule): inside the touched function and its immediate neighbours, fix red flags that are cheap and safe. Leave larger problems to the debt ledger — don't rewrite the module.
- **Separate commits.** Keep the behaviour change (fix/feature) and the design improvements in separate commits, so either can be reverted alone. If you are not the one committing, keep them as separate, clearly labelled steps and tell the user which hunk belongs to which.
- **Comments in code, not in commit messages** (ch. 16). The commit message says what changed; the why that future readers need goes in the code.

## Judgment calls

If a choice has two defensible answers (convention vs. principle, two designs with real trade-offs), do not decide silently. Check `.aposd/decisions.md`; if not covered, give the user the options with the trade-off in one line each, and offer to record the answer.
