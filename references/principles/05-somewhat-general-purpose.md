## 5. Somewhat general-purpose (ch. 6)

- Aim for **somewhat general-purpose** modules: functionality reflects today's needs, but the interface is general enough to support several uses. General-purpose interfaces tend to be simpler and deeper than special-purpose ones.
- The book's text-editor example: instead of `backspace(cursor)` and `delete(cursor)` in the text class (UI concepts leaking into the text class), provide `insert(position, string)` and `delete(start, end)`; the UI builds its operations on top.
- Questions to ask: What is the simplest interface that covers all current needs? In how many situations will this method be used (one = suspicious)? Is this API easy to use for my current needs (if not, it's too general)?
- **Push specialization upwards** (into the top-level code that knows the use case) **and downwards** (into low-level drivers), keeping the middle general.
- **Eliminate special cases in code** — design the normal case so it handles the edge naturally (e.g. an empty selection represented as a zero-length range rather than a separate "no selection" flag).
- Red flag **Special-General Mixture**: a general-purpose mechanism contains code specialized for one particular use.
