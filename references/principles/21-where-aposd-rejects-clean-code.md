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
