## 6. Different layer, different abstraction (ch. 7)

- Each layer should provide a different abstraction from the layers above and below. Adjacent layers with the same abstraction are a warning sign.
- **Pass-through method**: does little except call another method with the same or similar signature. Adds interface without functionality; responsibility division is muddled. Fix by exposing the lower layer directly, redistributing functionality, or merging the classes.
- Interface duplication is fine when each method gives significant new functionality (a dispatcher choosing among implementations; several implementations of one interface).
- **Decorators** are often shallow; before writing one, consider adding the function to the underlying class, merging it with the use case, or making it a standalone class instead.
- Interface vs. implementation: the class's interface should normally differ from its internal representation (don't expose the storage shape).
- **Pass-through variable**: a value passed through a long chain of methods that don't use it, only to reach a deep one. Options: a shared object already reachable, a global (rarely), or a **context object** that holds such state and is passed/stored once. Go's `context.Context` is a standard instance of this pattern.
