## 4. Information hiding and leakage (ch. 5)

- Each module should encapsulate **design decisions** (data formats, algorithms, protocols, low-level mechanisms) so they appear in its implementation and not its interface.
- **Information leakage**: one design decision is reflected in more than one module, so changing it means changing all of them. Can happen through an interface (exposing a format) or with no visible connection at all ("back-door" leakage: two modules both know a file format). Fix by merging the modules that share the knowledge, or by pulling the knowledge into a new module that owns it.
- **Temporal decomposition**: structuring code by the order things happen (read file → parse → modify → write) instead of by knowledge. Reader and writer then both know the format. Structure by what each module must know, not by execution order.
- **Overexposure**: an API that forces callers to know about rarely used features in order to use common ones. Use defaults.
- **Defaults**: the common case should need no extra knowledge (the book's HTTP example: the server, not every caller, should handle the common response details).
- Hiding applies inside a class too: keep instance variables used in few places; private methods can still leak among themselves.
- Taking it too far: do not hide information that callers genuinely need (e.g. a configuration they must actually control).
