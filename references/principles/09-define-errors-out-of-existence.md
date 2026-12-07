## 9. Define errors out of existence (ch. 10)

- Exceptions and error returns are one of the worst sources of complexity: every one is a special case callers must handle, and handlers are rarely tested.
- Throwing an error is often pushing a problem up to someone less able to deal with it. Reduce the number of places errors must be handled:
  - **Define errors out of existence**: change the semantics so the "error" is normal. The book's examples: deleting a file still open in Unix just works; `unset` of a missing variable should just succeed (the goal is "the variable no longer exists"); a substring with out-of-range indices returns the overlapping part (possibly empty).
  - **Mask** errors at a low level (e.g. TCP retransmits lost packets) so higher levels never see them.
  - **Aggregate** handling: one handler high up covers many sources (e.g. a web server's single top-level handler for malformed requests).
  - **Just crash** for errors that are rare and impossible to recover from sensibly (e.g. out of memory, internal invariant broken).
- **Design special cases out of existence** the same way (see `05-somewhat-general-purpose.md`).
- Taking it too far: don't hide errors that callers genuinely need to act on (e.g. network failure in a networking module's interface).
