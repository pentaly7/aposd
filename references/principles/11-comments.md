## 11. Comments (ch. 12, 13, 15, 16)

- The four excuses (good code is self-documenting; no time; comments go stale; comments I've seen are worthless) are all rejected. Code cannot capture abstractions, rationale, or informal interface behaviour.
- **Comments should describe things that are not obvious from the code.** Don't repeat the code (red flag **Comment Repeats Code**).
- **Interface comments** — on every class/type and every method/function — describe the abstraction: what it does, arguments and return values (including units, ranges, nil/empty meaning), side effects, errors, preconditions, ordering constraints. They must not describe how it works internally (red flag **Implementation Documentation Contaminates Interface**).
- **Implementation comments** explain *what* a block is doing at a higher level and *why* (non-obvious reasons, tricky cases); not *how* line by line.
- **Lower-level comments add precision** (units, inclusive/exclusive bounds, nullability, invariants on variables). **Higher-level comments add intuition** (the purpose, the big picture).
- **Cross-module design decisions** get documented in one central place and referenced.
- **Write the comments first** (ch. 15): write the interface comment before the body; if the comment is hard to write, the design is wrong (red flag **Hard to Describe**). The comment is a design tool.
- Comments belong next to the code they describe, not in commit messages; when code changes, update its comments in the same change; prefer higher-level comments because they age better; avoid duplicating documentation.
