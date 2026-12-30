# Common Python Bugs & Pitfalls

## Mutable Default Arguments
Default argument values are evaluated once at function definition time, not on each call. Using `def add(item, items=[]):` causes state to leak across calls. Always default to `None` and initialize the list, dict, or set inside the function body.

## Division by Zero
Check denominators before using `/`, `//`, or `%`, especially with user input or loop counters. Guard with `if denominator == 0:` or handle `ZeroDivisionError` explicitly with a meaningful fallback or error message.

## Bare Except Clauses
A bare `except:` catches `KeyboardInterrupt`, `SystemExit`, and `MemoryError`, hiding critical failures and making programs hard to stop. Catch specific exceptions such as `except ValueError:` or use `except Exception as err:` when logging unexpected failures.

## Identity vs Equality
Use `is` and `is not` only for singletons like `None`. Using `x is 1000` or `name is "admin"` compares object identity instead of value and can fail unpredictably across Python implementations. Use `==` and `!=` for value comparisons.

## Unreachable Code and Unused Variables
Statements placed directly after `return`, `break`, `continue`, or `raise` inside the same block never run and usually indicate a logic mistake or leftover code. Remove unused assignments or prefix intentionally ignored values with `_`.

## Scope and Undefined Variables
Referencing a variable before assignment or misspelling a name triggers `NameError` or `UnboundLocalError`. Avoid shadowing built-in names like `list`, `dict`, `id`, or `sum`.
