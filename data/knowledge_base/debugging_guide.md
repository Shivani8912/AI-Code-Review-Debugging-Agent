# Python Debugging Strategies & Traceback Guide

## Reading Python Tracebacks
Read tracebacks from the bottom up: the final line shows the exception type and message, while the frame immediately above it shows the exact file, line number, and function where the error occurred. Earlier frames trace the call chain that led there.

## Common Exception Types
- `SyntaxError` / `IndentationError`: malformed code or inconsistent indentation before execution starts.
- `NameError` / `UnboundLocalError`: misspelled identifier or variable read before assignment in the current scope.
- `TypeError`: operation applied to an incompatible type (e.g., adding `int` and `str`, or calling `None`).
- `ZeroDivisionError`: division or modulo with a denominator of `0`.
- `IndexError` / `KeyError`: accessing an out-of-range sequence index or missing dictionary key.
- `AttributeError`: accessing an attribute or method that does not exist on the object (often `None`).

## Minimal Reproduction and Verification
Isolate the failing code into the smallest snippet that reproduces the bug. Form a hypothesis about the root cause, verify values at the boundary right before the failing line, apply the smallest possible fix, and add a regression unit test to prevent the bug from returning.
