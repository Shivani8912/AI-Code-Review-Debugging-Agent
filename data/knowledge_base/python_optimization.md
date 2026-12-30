# Python Performance & Optimization Patterns

## Algorithmic Complexity and Lookups
Choosing the right data structure beats micro-optimizations. Checking `x in list_of_items` inside a loop is O(n) per iteration, turning the loop into O(n^2). Convert the collection to a `set` or `dict` before the loop for O(1) average lookup time.

## Avoiding Repeated String Concatenation
Strings in Python are immutable, so doing `result += chunk` in a loop repeatedly allocates new strings. Append fragments to a list and combine them once after the loop with `"".join(parts)`.

## Pythonic Iteration
Prefer direct iteration (`for item in items:`) over `for i in range(len(items)):`. When both index and value are needed, use `enumerate(items)`. Use `zip(a, b)` to iterate multiple sequences together cleanly.

## List Comprehensions and Generators
Simple loops that only append transformed elements to a list can be rewritten as list comprehensions (`[f(x) for x in items]`), which are concise and faster. When processing large streams without storing all results, use generator expressions `(f(x) for x in items)` to keep memory usage low.

## Function Complexity and Refactoring
High cyclomatic complexity and long functions (> 30 lines) are harder to read, test, and optimize. Break complex functions into cohesive helpers, reduce nesting with early returns, and group long parameter lists (> 5 arguments) into a `dataclass`.
