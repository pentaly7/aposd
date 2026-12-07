# APOSD principles — index

Paraphrase of John Ousterhout, *A Philosophy of Software Design*, 2nd edition (2021), written in the plugin's own words. The text lives in `principles/`, one file per topic, so each reviewer reads only what its lens needs. Together these files are the plugin's single source of truth: when they and a habit from training disagree, these files win. Chapter numbers are in each heading so the owner can check them against the book.

| File | Topic | Read by |
|---|---|---|
| `principles/01-the-goal-complexity.md` | Complexity: symptoms and causes (ch. 2) | obviousness, challenger |
| `principles/02-strategic-not-tactical.md` | Strategic vs tactical programming (ch. 3) | obviousness, challenger |
| `principles/03-deep-modules.md` | Deep modules, classitis (ch. 4) | depth, challenger |
| `principles/04-information-hiding-and-leakage.md` | Hiding, leakage, temporal decomposition (ch. 5) | hiding, challenger |
| `principles/05-somewhat-general-purpose.md` | General vs special purpose, special cases (ch. 6) | depth, errors, challenger |
| `principles/06-different-layer-different-abstraction.md` | Pass-through methods and variables, decorators (ch. 7) | depth, challenger |
| `principles/07-pull-complexity-downwards.md` | Pull complexity down, config parameters (ch. 8) | hiding, challenger |
| `principles/08-together-or-apart.md` | Together or apart, splitting methods (ch. 9) | depth, hiding, challenger |
| `principles/09-define-errors-out-of-existence.md` | Errors and special cases (ch. 10) | errors, challenger |
| `principles/10-design-it-twice.md` | Design it twice (ch. 11) | draft, depth (spec mode), challenger |
| `principles/11-comments.md` | Comments, comments first (ch. 12, 13, 15, 16) | comments |
| `principles/12-names.md` | Names (ch. 14) | comments |
| `principles/13-modifying-existing-code.md` | Modifying existing code (ch. 16) | comments, obviousness |
| `principles/14-consistency.md` | Consistency (ch. 17) | obviousness |
| `principles/15-obvious-code.md` | Obvious code (ch. 18) | obviousness |
| `principles/16-software-trends.md` | Inheritance, TDD, patterns, getters/setters (ch. 19) | depth |
| `principles/17-performance.md` | Designing for performance (ch. 20) | obviousness |
| `principles/18-decide-what-matters.md` | Decide what matters (ch. 21) | obviousness, challenger |
| `principles/19-the-design-principles-list.md` | The 16 design principles | elephant (main session) |
| `principles/20-the-red-flags-list.md` | The 14 red flags and which lens owns each | every reviewer, merger |
| `principles/21-where-aposd-rejects-clean-code.md` | Clean Code habits the plugin rejects | every reviewer, merger, elephant |

The main session (elephant) works from `writing-rules.md`, which condenses all of the above into what to do while writing, plus `19-…` and `21-…`. It opens a topic file only when a decision needs the detail.
