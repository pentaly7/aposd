# Findings: severity, scope and format

Every reviewer (lens agent) and the merger use this file. It is the contract between them and the `resolve` skill.

## Rules every finding must meet

1. **Cite APOSD.** Name the concept and chapter (e.g. "Pass-through method, ch. 7") and, if it matches, the red flag from the list in `principles/20-the-red-flags-list.md`. A finding that can only be justified by Clean Code or by general taste is not a finding — drop it.
2. **Point to exact location**: `path:line` or `path:start-end`, taken from the line numbers the Read tool or `grep -n` shows — never counted by eye. Wrong line numbers send the user to the wrong code. For specs: section heading.
3. **Say what complexity it causes**: change amplification, cognitive load, or unknown unknowns, and through dependency or obscurity (ch. 2). One sentence.
4. **Give a fix that itself complies with APOSD.** Never "split into smaller functions" for length, never "remove the comment". If two quite different fixes are reasonable, give both as options.
5. **Respect recorded decisions** in `.aposd/decisions.md`. Code that follows a recorded decision is not a finding. If the decision itself seems to cause harm here, say so once as Low with the decision ID.
6. **Unrecorded clash** (an idiom vs. APOSD, see `go-java.md` part B, or any similar convention-vs-principle tension): report it as `JUDGMENT` instead of a severity, with the options.

## Scope (what is fair game)

- **New code** (new files, new functions/types): everything.
- **Changed code**: the changed lines, the whole function/method they are in, and that function's interface comment.
- **Around the change in legacy code** (owner's rule: improve a little around touched code): problems in the same type/file near the change may be reported, but at most **Medium** unless the change made them worse.
- **Pre-existing problems elsewhere**: Low only, and only if directly relevant to the change.
- **Spec review**: the design as written — interfaces, what each module hides, error strategy, layering, alternatives considered.
- **Baseline review** (the user asked for a review of existing code, nothing was changed): every line of the named files/package is in scope and is judged as if it were new code, with the full severity scale. The user is asking what is wrong, so do not cap pre-existing problems. "Spreads to callers" for Critical means: the flaw is in the exported/public interface and existing callers already depend on it.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | The change adds a design flaw that will spread to callers or other modules, or breaks a recorded decision. | Exported API leaks an internal format; new error return that every caller must handle and that could be defined out; public interface exposing storage representation; temporal decomposition across new packages; breaks a recorded decision. |
| **High** | The change adds a clear red flag inside its own scope, or skips a firm rule. | New shallow module or pass-through layer; special-general mixture in new code; touched or new function without an interface comment; new module/public interface designed without design-it-twice; conjoined methods introduced; vague name on an exported identifier; Clean-Code-style split of a cohesive method. |
| **Medium** | Local obscurity or inconsistency that a reader will pay for, but contained. | Comment repeats code; implementation comment missing on a non-obvious block; vague local name; inconsistency with surrounding convention; generic container where a named type would be clearer. |
| **Low** | Minor or pre-existing; worth knowing. | Pre-existing red flag near the change; a wording improvement to a comment. |
| **JUDGMENT** | Two defensible options; the user must choose. | Any unrecorded clash. |

Critical and High block the task from finishing. Medium and Low are fixed if cheap, otherwise logged as debt.

## Output format (lens reports and merged report)

Use exactly this Markdown, so `resolve` can process it. Number IDs per report: lens prefix + number (`DEP-1`, `HID-1`, `ERR-1`, `COM-1`, `OBV-1`; merged report uses `F-1`…).

```markdown
# <Lens name> review — <code|spec|baseline> — <one-line subject>

Verdict: <PASS | FINDINGS>   Counts: C=<n> H=<n> M=<n> L=<n> J=<n>

## <ID> [<Critical|High|Medium|Low|JUDGMENT>] <short title>
- Where: <path:line(s) or spec section>
- APOSD: <concept, ch. N>; red flag: <name or "—">
- Complexity: <which symptom, via dependency/obscurity — one sentence>
- Evidence: <what in the code shows it — quote at most one short line>
- Fix: <one APOSD-compliant fix>  (or "Option A: … / Option B: …" for JUDGMENT)
- Cost: <cheap | not cheap>  (cheap = inside a file already changed, no public API change, under ~10 lines)

## Checked and fine
- <short list of things in this lens that were checked and are good — keeps the verdict honest>
```

A lens with nothing to report writes `Verdict: PASS`, zero counts, and the "Checked and fine" list. An empty or near-empty "Checked and fine" list is a sign the review was not done.
