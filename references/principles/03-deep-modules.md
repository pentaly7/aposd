## 3. Deep modules (ch. 4)

- A module = interface (what users must know) + implementation. "Module" means any unit with an interface: function, method, type, class, package, service.
- The interface includes **formal** parts (signatures) and **informal** parts (behaviour, side effects, ordering constraints, error conditions). Informal parts can only be described by comments.
- **Deep module**: lots of functionality behind a simple interface. Best ratio of benefit to cost. Examples the book praises: Unix file I/O (a handful of calls hiding enormous machinery), garbage collectors (no interface at all).
- **Shallow module**: interface nearly as complex as what it does. A method that just forwards, a class wrapping one call, a linked-list class. Shallow modules add interface cost without hiding anything.
- **Classitis**: the belief that classes should be small, producing many shallow classes whose combined interfaces are huge. The book's example is Java I/O needing `FileInputStream` + `BufferedInputStream` + `ObjectInputStream` stacked by hand just to read objects with buffering — buffering should have been the default.
- **Make the common case simple.** Interfaces should be designed so the most common usage is as simple as possible.
- A simple interface matters more than a simple implementation.
