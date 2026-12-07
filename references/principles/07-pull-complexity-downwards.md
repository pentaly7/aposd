## 7. Pull complexity downwards (ch. 8)

- It is more important for a module to have a simple interface than a simple implementation. If complexity is unavoidable, the module's implementer should absorb it, not its many callers.
- **Configuration parameters** often push complexity upward ("let the user decide"). Before adding one, ask whether the module can compute a good value itself. Provide good defaults when a parameter is truly needed.
- Taking it too far: don't pull down functionality unrelated to the module's existing job, and don't pull down if it doesn't simplify callers or if it leaks callers' knowledge into the module.
