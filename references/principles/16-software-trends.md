## 16. Software trends (ch. 19)

- **Inheritance**: interface inheritance is useful (one interface, many implementations, deep). Implementation inheritance creates dependencies between parent and children (information leakage); prefer composition.
- **Agile**: risk of tactical, feature-by-feature development. The increments of development should be **abstractions, not features**.
- **Unit tests**: valuable; they make refactoring safe.
- **Test-driven development**: the book is skeptical — it focuses attention on making the next test pass (tactical) rather than on the best design. Exception: when fixing a bug, write a failing test first.
- **Design patterns**: useful when they fit; the danger is over-application — forcing a pattern where a simpler design works.
- **Getters and setters**: shallow methods that expose internal state; avoid where possible. Exposing a field through a getter/setter is still exposing it.
