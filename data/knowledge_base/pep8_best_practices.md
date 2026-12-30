# Python PEP 8 Style & Code Quality Guide

## Indentation and Line Length
Use 4 spaces per indentation level and never mix tabs and spaces. Keep lines at or under 79 characters for code (72 for docstrings and comments) so diffs and side-by-side reviews remain readable.

## Naming Conventions
Use `snake_case` for functions, methods, and variables. Use `PascalCase` for class names and `UPPER_SNAKE_CASE` for module-level constants. Prefix internal helpers with a single leading underscore `_`.

## Imports
Group imports at the top of the file in three blocks separated by blank lines: standard library imports, third-party packages, and local application modules. Avoid wildcard imports (`from module import *`) because they obscure symbol origins and hide undefined-name bugs.

## Comparisons and Truthiness
Always compare against `None` using `is None` or `is not None`. Avoid comparing booleans with `== True` or `== False`; use `if flag:` or `if not flag:` directly. Use empty sequence truthiness (`if not items:`) instead of `if len(items) == 0:`.

## Docstrings and Comments
Write concise triple-quoted docstrings for modules, classes, and public functions explaining purpose, inputs, and return values. Use comments to explain *why* a non-obvious decision exists rather than restating what the line does.
