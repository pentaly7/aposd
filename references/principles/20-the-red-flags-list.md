## 20. The red flags list (2nd ed. summary)

| Red flag | Meaning | Lens |
|---|---|---|
| Shallow Module | Interface not much simpler than implementation | depth |
| Information Leakage | One design decision reflected in several modules | hiding |
| Temporal Decomposition | Structure follows execution order, not knowledge | hiding |
| Overexposure | Common use forces knowledge of rare features | depth |
| Pass-Through Method | Method only forwards to a similar method | depth |
| Repetition | Same nontrivial code repeated | hiding |
| Special-General Mixture | Special-purpose code inside general-purpose code | depth |
| Conjoined Methods | Can't understand one without the other | depth |
| Comment Repeats Code | Comment says what the code already says | comments |
| Implementation Documentation Contaminates Interface | Interface comment describes internals | comments |
| Vague Name | Name too imprecise to convey useful information | comments |
| Hard to Pick Name | No precise, intuitive name exists | comments |
| Hard to Describe | Complete documentation must be long | comments |
| Nonobvious Code | Meaning not clear from a quick read | obviousness |

Errors lens owns `09-define-errors-out-of-existence.md` and special-case elimination; it has no single named red flag in the book's list but cites ch. 10.
