## 15. Obvious code (ch. 18)

- Code is obvious if a reader's quick first guess about what it does is correct. Design for ease of reading, not ease of writing.
- Make code more obvious with precise names, consistency, judicious whitespace, and comments.
- Things that make code less obvious: event-driven / callback flow without documentation; generic containers (`Pair`, tuples, `map[string]interface{}`) instead of named types; declaration type different from allocation type; code that violates reader expectations (e.g. work continuing in a background goroutine/thread after an apparent return).
- Red flag **Nonobvious Code**: behaviour or meaning can't be understood with a quick read.
