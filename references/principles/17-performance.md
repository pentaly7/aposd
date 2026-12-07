## 17. Performance (ch. 20)

- Know what is naturally expensive (network, I/O, allocation, cache misses) and choose the naturally efficient design when it's no more complex.
- Measure before optimizing. When optimizing, design around the **critical path**: find the minimal code the common case must execute, make it simple and fast, handle special cases off the path.
- Clean design and high performance are usually compatible; complexity tends to make code slower.
