# APOSD principles — the plugin's single source of truth

Paraphrase of John Ousterhout, *A Philosophy of Software Design*, 2nd edition (2021). Written in the plugin's own words; chapter numbers are given so the owner can check each entry against the book. When this file and a habit from training disagree, this file wins.

## Contents
1. The goal: complexity (ch. 2)
2. Strategic, not tactical (ch. 3)
3. Deep modules (ch. 4)
4. Information hiding and leakage (ch. 5)
5. Somewhat general-purpose (ch. 6)
6. Different layer, different abstraction (ch. 7)
7. Pull complexity downwards (ch. 8)
8. Together or apart (ch. 9)
9. Define errors out of existence (ch. 10)
10. Design it twice (ch. 11)
11. Comments (ch. 12, 13, 15, 16)
12. Names (ch. 14)
13. Modifying existing code (ch. 16)
14. Consistency (ch. 17)
15. Obvious code (ch. 18)
16. Software trends (ch. 19)
17. Performance (ch. 20)
18. Decide what matters (ch. 21)
19. The design principles list
20. The red flags list
21. Where APOSD rejects Clean Code

---

## 1. The goal: complexity (ch. 2)

Complexity is anything in the structure of a system that makes it hard to understand or change. It shows up three ways:
- **Change amplification** — one simple change needs edits in many places.
- **Cognitive load** — how much a developer must know to make a change safely.
- **Unknown unknowns** — it is not even clear what must be changed or known. The worst of the three.

Complexity has two causes: **dependencies** (code cannot be understood or changed in isolation) and **obscurity** (important information is not obvious). It is **incremental**: no single shortcut ruins a system, hundreds of small ones do, so small things matter.

Use: every finding should say which symptom it causes and which cause it comes from.

## 2. Strategic, not tactical (ch. 3)

- **Tactical programming** aims at getting the current feature working fast; each shortcut adds a little complexity. A "tactical tornado" ships fast and leaves a mess for others.
- **Strategic programming**: working code is not enough; the primary goal is a great design that also works. Invest continually — the book suggests roughly 10–20% of development time — in design improvements.
- When you find a design problem in code you are touching, fix it (a little) rather than work around it.

Use: special-case patches, boolean flags bolted onto a function, copy-paste to avoid touching a shared module, and "TODO: clean up later" are tactical signals.

## 3. Deep modules (ch. 4)

- A module = interface (what users must know) + implementation. "Module" means any unit with an interface: function, method, type, class, package, service.
- The interface includes **formal** parts (signatures) and **informal** parts (behaviour, side effects, ordering constraints, error conditions). Informal parts can only be described by comments.
- **Deep module**: lots of functionality behind a simple interface. Best ratio of benefit to cost. Examples the book praises: Unix file I/O (a handful of calls hiding enormous machinery), garbage collectors (no interface at all).
- **Shallow module**: interface nearly as complex as what it does. A method that just forwards, a class wrapping one call, a linked-list class. Shallow modules add interface cost without hiding anything.
- **Classitis**: the belief that classes should be small, producing many shallow classes whose combined interfaces are huge. The book's example is Java I/O needing `FileInputStream` + `BufferedInputStream` + `ObjectInputStream` stacked by hand just to read objects with buffering — buffering should have been the default.
- **Make the common case simple.** Interfaces should be designed so the most common usage is as simple as possible.
- A simple interface matters more than a simple implementation.

## 4. Information hiding and leakage (ch. 5)

- Each module should encapsulate **design decisions** (data formats, algorithms, protocols, low-level mechanisms) so they appear in its implementation and not its interface.
- **Information leakage**: one design decision is reflected in more than one module, so changing it means changing all of them. Can happen through an interface (exposing a format) or with no visible connection at all ("back-door" leakage: two modules both know a file format). Fix by merging the modules that share the knowledge, or by pulling the knowledge into a new module that owns it.
- **Temporal decomposition**: structuring code by the order things happen (read file → parse → modify → write) instead of by knowledge. Reader and writer then both know the format. Structure by what each module must know, not by execution order.
- **Overexposure**: an API that forces callers to know about rarely used features in order to use common ones. Use defaults.
- **Defaults**: the common case should need no extra knowledge (the book's HTTP example: the server, not every caller, should handle the common response details).
- Hiding applies inside a class too: keep instance variables used in few places; private methods can still leak among themselves.
- Taking it too far: do not hide information that callers genuinely need (e.g. a configuration they must actually control).

## 5. Somewhat general-purpose (ch. 6)

- Aim for **somewhat general-purpose** modules: functionality reflects today's needs, but the interface is general enough to support several uses. General-purpose interfaces tend to be simpler and deeper than special-purpose ones.
- The book's text-editor example: instead of `backspace(cursor)` and `delete(cursor)` in the text class (UI concepts leaking into the text class), provide `insert(position, string)` and `delete(start, end)`; the UI builds its operations on top.
- Questions to ask: What is the simplest interface that covers all current needs? In how many situations will this method be used (one = suspicious)? Is this API easy to use for my current needs (if not, it's too general)?
- **Push specialization upwards** (into the top-level code that knows the use case) **and downwards** (into low-level drivers), keeping the middle general.
- **Eliminate special cases in code** — design the normal case so it handles the edge naturally (e.g. an empty selection represented as a zero-length range rather than a separate "no selection" flag).
- Red flag **Special-General Mixture**: a general-purpose mechanism contains code specialized for one particular use.

## 6. Different layer, different abstraction (ch. 7)

- Each layer should provide a different abstraction from the layers above and below. Adjacent layers with the same abstraction are a warning sign.
- **Pass-through method**: does little except call another method with the same or similar signature. Adds interface without functionality; responsibility division is muddled. Fix by exposing the lower layer directly, redistributing functionality, or merging the classes.
- Interface duplication is fine when each method gives significant new functionality (a dispatcher choosing among implementations; several implementations of one interface).
- **Decorators** are often shallow; before writing one, consider adding the function to the underlying class, merging it with the use case, or making it a standalone class instead.
- Interface vs. implementation: the class's interface should normally differ from its internal representation (don't expose the storage shape).
- **Pass-through variable**: a value passed through a long chain of methods that don't use it, only to reach a deep one. Options: a shared object already reachable, a global (rarely), or a **context object** that holds such state and is passed/stored once. Go's `context.Context` is a standard instance of this pattern.

## 7. Pull complexity downwards (ch. 8)

- It is more important for a module to have a simple interface than a simple implementation. If complexity is unavoidable, the module's implementer should absorb it, not its many callers.
- **Configuration parameters** often push complexity upward ("let the user decide"). Before adding one, ask whether the module can compute a good value itself. Provide good defaults when a parameter is truly needed.
- Taking it too far: don't pull down functionality unrelated to the module's existing job, and don't pull down if it doesn't simplify callers or if it leaks callers' knowledge into the module.

## 8. Together or apart (ch. 9)

- Bring code together when pieces **share information**, when combining **simplifies the interface**, when it **removes duplication**, or when they are **used together** bidirectionally.
- Separate **general-purpose** from **special-purpose** code.
- **Splitting methods**: length alone is never a reason. Split only if the result is cleaner abstractions — ideally a subtask with a clean, general interface, or when the original method does two genuinely independent things. Each piece should be understandable on its own.
- Red flag **Conjoined Methods**: you can't understand one method without reading another.
- **Repetition** (the same code over and over) signals a missing abstraction.
- 2nd edition explicitly disagrees with Clean Code's very short functions: many tiny methods increase interfaces and force readers to jump between conjoined pieces; a longer method with a simple signature that is easy to read top to bottom is fine.

## 9. Define errors out of existence (ch. 10)

- Exceptions and error returns are one of the worst sources of complexity: every one is a special case callers must handle, and handlers are rarely tested.
- Throwing an error is often pushing a problem up to someone less able to deal with it. Reduce the number of places errors must be handled:
  - **Define errors out of existence**: change the semantics so the "error" is normal. The book's examples: deleting a file still open in Unix just works; `unset` of a missing variable should just succeed (the goal is "the variable no longer exists"); a substring with out-of-range indices returns the overlapping part (possibly empty).
  - **Mask** errors at a low level (e.g. TCP retransmits lost packets) so higher levels never see them.
  - **Aggregate** handling: one handler high up covers many sources (e.g. a web server's single top-level handler for malformed requests).
  - **Just crash** for errors that are rare and impossible to recover from sensibly (e.g. out of memory, internal invariant broken).
- **Design special cases out of existence** the same way (see §5).
- Taking it too far: don't hide errors that callers genuinely need to act on (e.g. network failure in a networking module's interface).

## 10. Design it twice (ch. 11)

- For every significant design decision (a module's interface, a class split, a protocol), sketch at least two **radically different** approaches before choosing. Compare them on interface simplicity, generality, efficiency, and how much each hides.
- Even if the first idea wins, comparing teaches why. The best design may combine features.
- Done at the interface level first; it is cheap (sketches, not code).

## 11. Comments (ch. 12, 13, 15, 16)

- The four excuses (good code is self-documenting; no time; comments go stale; comments I've seen are worthless) are all rejected. Code cannot capture abstractions, rationale, or informal interface behaviour.
- **Comments should describe things that are not obvious from the code.** Don't repeat the code (red flag **Comment Repeats Code**).
- **Interface comments** — on every class/type and every method/function — describe the abstraction: what it does, arguments and return values (including units, ranges, nil/empty meaning), side effects, errors, preconditions, ordering constraints. They must not describe how it works internally (red flag **Implementation Documentation Contaminates Interface**).
- **Implementation comments** explain *what* a block is doing at a higher level and *why* (non-obvious reasons, tricky cases); not *how* line by line.
- **Lower-level comments add precision** (units, inclusive/exclusive bounds, nullability, invariants on variables). **Higher-level comments add intuition** (the purpose, the big picture).
- **Cross-module design decisions** get documented in one central place and referenced.
- **Write the comments first** (ch. 15): write the interface comment before the body; if the comment is hard to write, the design is wrong (red flag **Hard to Describe**). The comment is a design tool.
- Comments belong next to the code they describe, not in commit messages; when code changes, update its comments in the same change; prefer higher-level comments because they age better; avoid duplicating documentation.

## 12. Names (ch. 14)

- A name should create an accurate image of what the thing is. **Precise** over generic (`count`, `data`, `result`, `info`, `manager`, `x` are vague unless the scope is tiny and obvious).
- If it's **hard to pick a precise name**, the thing may not have a clean design (red flag **Hard to Pick Name**).
- **Consistent**: the same name always means the same thing, and the same thing always has the same name; never use one name for two different things.
- Avoid extra words that add nothing (`fileObject`, `theData`).
- 2nd edition discusses Go's culture of very short names and disagrees with it in part: names should be judged by readers, and a name that is short but ambiguous is a defect. Short names are fine only where scope is tiny and usage is conventional (loop indices, a receiver).

## 13. Modifying existing code (ch. 16)

- Stay strategic when modifying: after the change, the system should look as if it had been designed with this change in mind from the start. Resist the smallest-diff patch if it leaves a worse structure; but make the improvements proportionate.
- Keep comments near the code, update them with the code, check the diff for stale comments.

## 14. Consistency (ch. 17)

- Similar things done in similar ways: names, coding style, interfaces with multiple implementations, design patterns, invariants.
- Ensure consistency by documenting conventions, enforcing them with tools, and "when in Rome" — follow existing conventions in the code you touch.
- Don't change an existing convention unless the new one is significantly better and you will apply it everywhere; a half-migrated convention is worse than either.

## 15. Obvious code (ch. 18)

- Code is obvious if a reader's quick first guess about what it does is correct. Design for ease of reading, not ease of writing.
- Make code more obvious with precise names, consistency, judicious whitespace, and comments.
- Things that make code less obvious: event-driven / callback flow without documentation; generic containers (`Pair`, tuples, `map[string]interface{}`) instead of named types; declaration type different from allocation type; code that violates reader expectations (e.g. work continuing in a background goroutine/thread after an apparent return).
- Red flag **Nonobvious Code**: behaviour or meaning can't be understood with a quick read.

## 16. Software trends (ch. 19)

- **Inheritance**: interface inheritance is useful (one interface, many implementations, deep). Implementation inheritance creates dependencies between parent and children (information leakage); prefer composition.
- **Agile**: risk of tactical, feature-by-feature development. The increments of development should be **abstractions, not features**.
- **Unit tests**: valuable; they make refactoring safe.
- **Test-driven development**: the book is skeptical — it focuses attention on making the next test pass (tactical) rather than on the best design. Exception: when fixing a bug, write a failing test first.
- **Design patterns**: useful when they fit; the danger is over-application — forcing a pattern where a simpler design works.
- **Getters and setters**: shallow methods that expose internal state; avoid where possible. Exposing a field through a getter/setter is still exposing it.

## 17. Performance (ch. 20)

- Know what is naturally expensive (network, I/O, allocation, cache misses) and choose the naturally efficient design when it's no more complex.
- Measure before optimizing. When optimizing, design around the **critical path**: find the minimal code the common case must execute, make it simple and fast, handle special cases off the path.
- Clean design and high performance are usually compatible; complexity tends to make code slower.

## 18. Decide what matters (ch. 21, new in 2nd ed.)

- Good design separates what matters from what doesn't, and emphasizes what matters. Structure systems around the things that matter; minimize the number of things that matter.
- Emphasize by prominence (appear in interfaces, names), repetition (key ideas appear consistently), and centrality (at the heart of structure).
- Mistakes: treating too many things as important (clutter), or failing to recognize something important (unknown unknowns).

## 19. The design principles list (2nd ed. summary, paraphrased)

1. Complexity is incremental; sweat the small stuff.
2. Working code isn't enough.
3. Make continual small investments to improve the design.
4. Modules should be deep.
5. Make the most common usage as simple as possible.
6. A simple interface matters more than a simple implementation.
7. General-purpose modules are deeper.
8. Separate general-purpose and special-purpose code.
9. Different layers should have different abstractions.
10. Pull complexity downward.
11. Define errors and special cases out of existence.
12. Design it twice.
13. Comments should describe things that aren't obvious from the code.
14. Design for ease of reading, not ease of writing.
15. Increments of development should be abstractions, not features.
16. Separate what matters from what doesn't, and emphasize what matters.

## 20. The red flags list (2nd ed. summary)

| Red flag | Meaning | Lens |
|---|---|---|
| Shallow Module | Interface not much simpler than implementation | depth |
| Information Leakage | One design decision reflected in several modules | hiding |
| Temporal Decomposition | Structure follows execution order, not knowledge | hiding |
| Overexposure | Common use forces knowledge of rare features | depth |
| Pass-Through Method | Method only forwards to a similar method | depth |
| Repetition | Same nontrivial code repeated | hiding |
| Special-General Mixture | Special-purpose code inside general-purpose code | depth |
| Conjoined Methods | Can't understand one without the other | depth |
| Comment Repeats Code | Comment says what the code already says | comments |
| Implementation Documentation Contaminates Interface | Interface comment describes internals | comments |
| Vague Name | Name too imprecise to convey useful information | comments |
| Hard to Pick Name | No precise, intuitive name exists | comments |
| Hard to Describe | Complete documentation must be long | comments |
| Nonobvious Code | Meaning not clear from a quick read | obviousness |

Errors lens owns §9 and special-case elimination; it has no single named red flag in the book's list but cites ch. 10.

## 21. Where APOSD rejects Clean Code

These are the habits most likely to leak in from training. The plugin never applies the left column and treats it as a finding when it appears in generated code.

| Clean Code habit | APOSD position | What to do instead |
|---|---|---|
| Functions should be very short (a few lines) | Length is not a reason to split; tiny functions create shallow, conjoined methods (ch. 9) | Keep a method whole while it reads top-to-bottom and has a simple interface |
| Split until each function "does one thing" | Split only when the piece is a clean, independently understandable abstraction (ch. 9) | Ask: does the split hide something and simplify callers? |
| Comments are a failure to express yourself in code | Comments capture abstraction and rationale code cannot (ch. 12–13) | Interface comment on every type and function; *why* comments inside |
| Self-documenting names replace comments | Names help, but informal interface behaviour needs comments (ch. 13–14) | Precise names *and* interface comments |
| Many small classes, single responsibility at any cost | Classitis; many shallow classes (ch. 4) | Fewer, deeper modules |
| TDD drives the design | TDD is tactical; design abstractions deliberately (ch. 19) | Design first (design it twice), test thoroughly; failing test first only for bug fixes |
| Wrap everything in interfaces/abstractions for testability | One-implementation interfaces are usually shallow (ch. 4, 7) | Introduce an interface when it hides real variation |
| Throw/return errors for every unusual input | Define errors out of existence (ch. 10) | Make the operation's semantics cover the case |

Rules that both books share (precise names, avoid duplication, consistency) are applied — but cited by their APOSD chapter, never by Clean Code.
