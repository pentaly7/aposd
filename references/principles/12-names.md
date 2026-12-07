## 12. Names (ch. 14)

- A name should create an accurate image of what the thing is. **Precise** over generic (`count`, `data`, `result`, `info`, `manager`, `x` are vague unless the scope is tiny and obvious).
- If it's **hard to pick a precise name**, the thing may not have a clean design (red flag **Hard to Pick Name**).
- **Consistent**: the same name always means the same thing, and the same thing always has the same name; never use one name for two different things.
- Avoid extra words that add nothing (`fileObject`, `theData`).
- 2nd edition discusses Go's culture of very short names and disagrees with it in part: names should be judged by readers, and a name that is short but ambiguous is a defect. Short names are fine only where scope is tiny and usage is conventional (loop indices, a receiver).
