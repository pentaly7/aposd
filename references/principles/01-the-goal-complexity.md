## 1. The goal: complexity (ch. 2)

Complexity is anything in the structure of a system that makes it hard to understand or change. It shows up three ways:
- **Change amplification** — one simple change needs edits in many places.
- **Cognitive load** — how much a developer must know to make a change safely.
- **Unknown unknowns** — it is not even clear what must be changed or known. The worst of the three.

Complexity has two causes: **dependencies** (code cannot be understood or changed in isolation) and **obscurity** (important information is not obvious). It is **incremental**: no single shortcut ruins a system, hundreds of small ones do, so small things matter.

Use: every finding should say which symptom it causes and which cause it comes from.
