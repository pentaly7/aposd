# Go and Java: applying APOSD

How APOSD maps onto Go and Java idioms. Part A lists things that are simply good or bad. Part B lists **known clashes**: a language or framework idiom pulls one way, APOSD the other. Each clash is a judgment call. Ask the user once, record the answer with `decision-add` (see `project-files.md`), and follow the recorded decision afterwards without asking again.

## A. Direct mappings

### Go
- **Deep exemplars to imitate**: `io.Reader`/`io.Writer` (one method, huge range of implementations), `net/http`'s `http.Handler`, `os.File`. Small *interfaces* in Go are fine — depth is about how much a module hides, not how many methods it has.
- **Package = module.** The package's exported identifiers are its interface. Judge depth at package level as well as type level. Many tiny packages that each export one thing is classitis.
- **Package by layer** (`handlers/`, `services/`, `repositories/`, `models/`) tends toward temporal/layer decomposition and pass-throughs; package by what is hidden (`billing/`, `ratelimit/`) tends toward depth.
- **Interface comments** are Go doc comments: start with the identifier's name, sit directly above the declaration. Package comment in `doc.go` or above `package` for every package created.
- **Errors**: prefer semantics that remove the error (`delete(m, k)` on a missing key is a no-op; returning an empty slice for "nothing found" instead of an error). Use `errors.Is/As`-compatible sentinel or typed errors only for conditions callers truly branch on. Wrap with `%w` to add context once, at a boundary — not at every level (aggregation).
- **Panics** = "just crash" for broken invariants only; never for input the caller could reasonably send.
- **Zero values**: design types so the zero value is usable — Go's version of "make the common case need no configuration".
- **`context.Context`** is a context object for pass-through variables (ch. 7). Fine to pass; don't stuff unrelated business values in it.
- **Generic containers** (`map[string]interface{}`, `[]any`, anonymous structs crossing package boundaries) are nonobvious code; use named types.
- **Goroutines started inside a function that appears synchronous** violate reader expectations unless the interface comment says so.

### Java
- **Getters/setters** on every field = shallow + exposes representation (ch. 19). Prefer behaviour methods; records for plain data are fine.
- **Implementation inheritance** couples parent and child; prefer composition. Interface inheritance with several real implementations is good.
- **`IFoo` + `FooImpl` with a single implementation** = a shallow extra interface; it adds a name and a file and hides nothing.
- **Checked exceptions** spread error knowledge through every signature on the path (leakage). Define the error out, handle it where it can be handled, or aggregate.
- **Decorator stacks** (the Java I/O example in ch. 4) — the common configuration should be the default.
- **Javadoc** is the interface comment: on every public and protected type and method, and on package-private/private methods that are touched (owner's rule). `@param`/`@return`/`@throws` should add precision (units, null meaning, ranges), not restate the type.
- **Lombok** generating getters/setters/builders hides the boilerplate but not the shallowness — the interface is still exposed state.
- **Optional / null**: state in the interface comment what absence means.

## B. Known clashes — ask once, then record

| ID hint | Clash | Options to offer |
|---|---|---|
| go-errcheck | Go's explicit `if err != nil { return err }` at every level vs. defining errors out / aggregating | (a) Keep idiomatic checks, but every new error return must justify why it can't be defined out; (b) actively redesign to remove error returns where semantics allow, keep checks elsewhere |
| go-short-names | Go culture's very short names vs. APOSD precision | (a) Short names only for receivers, loop indices, and scopes under ~10 lines; (b) Go style everywhere; (c) precise names everywhere |
| go-package-layout | Existing package-by-layer layout vs. packaging by hidden knowledge | (a) Keep layout in legacy, new code packaged by knowledge; (b) keep layout everywhere; (c) migrate gradually as modules are touched |
| java-spring-layers | Controller → Service → Repository where Service only forwards (pass-through) | (a) Allow pass-through service methods as a framework convention; (b) let controllers call repositories directly when the service adds nothing; (c) require services to hold real logic, merging thin ones |
| java-accessors | Getters/setters on entities/DTOs (framework requires them) vs. shallow exposure | (a) Allow on persistence/DTO types only, not on domain types; (b) allow everywhere; (c) avoid everywhere, use records/behaviour methods |
| java-interface-per-class | Single-implementation interfaces for mocking/DI vs. shallow interfaces | (a) Only when there are or will soon be two implementations; (b) allowed for framework boundaries (Spring beans, ports); (c) project convention, keep |
| java-checked-exceptions | Checked exceptions in signatures vs. leakage | (a) Convert to unchecked at module boundary; (b) keep checked where the caller can act; (c) project convention |
| legacy-convention | Legacy code follows a convention APOSD dislikes (ch. 17: consistency) | (a) Follow the existing convention in that module ("when in Rome"); (b) change it in touched code only — warn this creates inconsistency; (c) change it across the module in a separate commit |
| test-style | Test-first (TDD) vs. design-first | (a) Design first, tests after, failing test first only for bug fixes (book's position); (b) project uses TDD — keep |

When a clash is not in this table but has the same shape (a convention vs. a principle, both defensible), treat it the same way: options, user picks, record.
