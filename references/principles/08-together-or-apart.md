## 8. Together or apart (ch. 9)

- Bring code together when pieces **share information**, when combining **simplifies the interface**, when it **removes duplication**, or when they are **used together** bidirectionally.
- Separate **general-purpose** from **special-purpose** code.
- **Splitting methods**: length alone is never a reason. Split only if the result is cleaner abstractions — ideally a subtask with a clean, general interface, or when the original method does two genuinely independent things. Each piece should be understandable on its own.
- Red flag **Conjoined Methods**: you can't understand one method without reading another.
- **Repetition** (the same code over and over) signals a missing abstraction.
- 2nd edition explicitly disagrees with Clean Code's very short functions: many tiny methods increase interfaces and force readers to jump between conjoined pieces; a longer method with a simple signature that is easy to read top to bottom is fine.
