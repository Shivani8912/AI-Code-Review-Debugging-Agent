"""AST-based code complexity analysis and optimization recommendations."""

import ast

_SEVERITY_ORDER = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
_PENALTY = {"High": 15, "Medium": 8, "Low": 3}


def _cyclomatic_complexity(func_node):
    """Estimate McCabe cyclomatic complexity for a function node."""
    complexity = 1
    for node in ast.walk(func_node):
        if isinstance(
            node,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.IfExp,
                ast.Assert,
            ),
        ):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += max(0, len(node.values) - 1)
        elif isinstance(node, ast.comprehension):
            complexity += 1 + len(node.ifs)
    return complexity


def _max_loop_depth(root):
    """Return the deepest nesting depth of loops inside an AST node."""
    loop_types = (ast.For, ast.AsyncFor, ast.While)
    max_depth = 0
    found = []

    def walk(node, depth):
        nonlocal max_depth
        if isinstance(node, loop_types):
            new_depth = depth + 1
            if new_depth > max_depth:
                max_depth = new_depth
            if new_depth >= 2:
                found.append((node.lineno, new_depth))
            for child in ast.iter_child_nodes(node):
                walk(child, new_depth)
        else:
            for child in ast.iter_child_nodes(node):
                walk(child, depth)

    walk(root, 0)
    return max_depth, found


def _is_range_len_call(node):
    """Return True if node matches range(len(...))."""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "range"
        and len(node.args) == 1
        and isinstance(node.args[0], ast.Call)
        and isinstance(node.args[0].func, ast.Name)
        and node.args[0].func.id == "len"
    )


def analyze_optimization(code):
    """
    Analyze Python source code for complexity and optimization opportunities.

    Returns a dict containing score, metrics, functions, and suggestions.
    """
    empty_metrics = {
        "max_complexity": 0,
        "avg_complexity": 0.0,
        "max_loop_depth": 0,
        "function_count": 0,
        "suggestion_count": 0,
    }

    if not code or not code.strip():
        return {
            "score": 0,
            "metrics": empty_metrics,
            "functions": [],
            "suggestions": [{
                "category": "Input",
                "line": "-",
                "severity": "Info",
                "message": "No code provided for optimization analysis.",
                "recommendation": "Submit Python code to analyze performance and complexity.",
            }],
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return {
            "score": 0,
            "metrics": empty_metrics,
            "functions": [],
            "suggestions": [{
                "category": "Syntax Error",
                "line": error.lineno,
                "severity": "High",
                "message": f"Cannot analyze optimization due to syntax error: {error.msg}",
                "recommendation": "Fix the syntax error first (see Bug Detection or Debugger).",
            }],
        }

    functions = []
    suggestions = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end_lineno = getattr(node, "end_lineno", node.lineno) or node.lineno
            length = max(1, end_lineno - node.lineno + 1)
            params = (
                len(node.args.posonlyargs)
                + len(node.args.args)
                + len(node.args.kwonlyargs)
                + (1 if node.args.vararg else 0)
                + (1 if node.args.kwarg else 0)
            )
            complexity = _cyclomatic_complexity(node)
            functions.append({
                "name": node.name,
                "line": node.lineno,
                "length": length,
                "params": params,
                "complexity": complexity,
            })

            if complexity > 15:
                suggestions.append({
                    "category": "High Complexity",
                    "line": node.lineno,
                    "severity": "High",
                    "message": (
                        f"Function '{node.name}' has high cyclomatic complexity ({complexity})."
                    ),
                    "recommendation": "Split into smaller helper functions or simplify branching.",
                })
            elif complexity > 10:
                suggestions.append({
                    "category": "Moderate Complexity",
                    "line": node.lineno,
                    "severity": "Medium",
                    "message": (
                        f"Function '{node.name}' has cyclomatic complexity ({complexity})."
                    ),
                    "recommendation": "Consider decomposing conditional logic for maintainability.",
                })

            if length > 30:
                suggestions.append({
                    "category": "Long Function",
                    "line": node.lineno,
                    "severity": "Medium",
                    "message": f"Function '{node.name}' is {length} lines long.",
                    "recommendation": "Extract cohesive steps into smaller, focused functions.",
                })

            if params > 5:
                suggestions.append({
                    "category": "Too Many Parameters",
                    "line": node.lineno,
                    "severity": "Low",
                    "message": f"Function '{node.name}' takes {params} parameters.",
                    "recommendation": "Group related parameters into a dataclass or config dict.",
                })

    max_depth, nested_loops = _max_loop_depth(tree)
    reported_nested_lines = set()
    for lineno, depth in nested_loops:
        if lineno in reported_nested_lines:
            continue
        reported_nested_lines.add(lineno)
        severity = "High" if depth >= 3 else "Medium"
        suggestions.append({
            "category": "Nested Loops",
            "line": lineno,
            "severity": severity,
            "message": f"Nested loop detected (depth {depth}, potential O(n^{depth}) complexity).",
            "recommendation": "Consider dicts/sets for lookups, itertools, or vectorized operations.",
        })

    # Track variables initialized to string literals for loop concatenation detection.
    string_vars = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            if (
                isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ) or isinstance(node.value, ast.JoinedStr):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        string_vars.add(target.id)

    for node in ast.walk(tree):
        if isinstance(node, ast.For):
            if _is_range_len_call(node.iter):
                suggestions.append({
                    "category": "Loop Pattern",
                    "line": node.lineno,
                    "severity": "Low",
                    "message": "Iterating with 'range(len(...))' detected.",
                    "recommendation": "Use direct iteration or 'enumerate(...)' for cleaner Pythonic code.",
                })

            if (
                len(node.body) == 1
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Call)
                and isinstance(node.body[0].value.func, ast.Attribute)
                and node.body[0].value.func.attr == "append"
                and not node.orelse
            ):
                suggestions.append({
                    "category": "List Comprehension",
                    "line": node.lineno,
                    "severity": "Low",
                    "message": "Simple loop appending to a list can often be a list comprehension.",
                    "recommendation": "Rewrite as '[expr for item in iterable]' for clarity and speed.",
                })

        if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            for child in ast.walk(node):
                if isinstance(child, ast.AugAssign) and isinstance(child.op, ast.Add):
                    is_str_rhs = isinstance(child.value, ast.JoinedStr) or (
                        isinstance(child.value, ast.Constant)
                        and isinstance(child.value.value, str)
                    )
                    is_str_lhs = (
                        isinstance(child.target, ast.Name)
                        and child.target.id in string_vars
                    )
                    if is_str_rhs or is_str_lhs:
                        suggestions.append({
                            "category": "String Concatenation",
                            "line": child.lineno,
                            "severity": "Medium",
                            "message": "Repeated string concatenation ('+=') inside a loop detected.",
                            "recommendation": "Accumulate fragments in a list and combine once with ''.join(...).",
                        })
                        break

            for child in ast.walk(node):
                if isinstance(child, ast.Compare):
                    for op, comp in zip(child.ops, child.comparators):
                        if (
                            isinstance(op, (ast.In, ast.NotIn))
                            and isinstance(comp, ast.List)
                            and len(comp.elts) >= 3
                        ):
                            suggestions.append({
                                "category": "Membership Lookup",
                                "line": child.lineno,
                                "severity": "Low",
                                "message": "Membership test against a list literal inside a loop.",
                                "recommendation": "Use a set literal '{...}' for O(1) average lookup time.",
                            })
                            break

    # Deduplicate findings reported across nested loops.
    deduped = []
    seen_keys = set()
    for item in suggestions:
        key = (item["category"], item["line"])
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduped.append(item)
    suggestions = deduped

    functions.sort(key=lambda fn: (-fn["complexity"], fn["line"]))
    suggestions.sort(
        key=lambda s: (
            _SEVERITY_ORDER.get(s["severity"], 9),
            s["line"] if isinstance(s["line"], int) else 0,
        )
    )

    real_suggestions = [s for s in suggestions if s["severity"] != "Info"]
    penalty = sum(_PENALTY.get(s["severity"], 0) for s in real_suggestions)
    score = max(0, min(100, 100 - penalty))

    max_complexity = max((fn["complexity"] for fn in functions), default=0)
    avg_complexity = (
        round(sum(fn["complexity"] for fn in functions) / len(functions), 2)
        if functions
        else 0.0
    )

    if not suggestions:
        suggestions.append({
            "category": "Clean",
            "line": "-",
            "severity": "Info",
            "message": "No obvious complexity or performance anti-patterns detected.",
            "recommendation": "Profile with real workloads if further optimization is needed.",
        })

    return {
        "score": score,
        "metrics": {
            "max_complexity": max_complexity,
            "avg_complexity": avg_complexity,
            "max_loop_depth": max_depth,
            "function_count": len(functions),
            "suggestion_count": len(real_suggestions),
        },
        "functions": functions,
        "suggestions": suggestions,
    }


def format_optimization_report(report):
    """Format optimization analysis into a plain-text summary."""
    if not report:
        return "No optimization report available."

    metrics = report.get("metrics", {})
    lines = [
        f"Optimization Score: {report.get('score', 0)} / 100",
        (
            f"Functions: {metrics.get('function_count', 0)}, "
            f"Max Complexity: {metrics.get('max_complexity', 0)}, "
            f"Avg Complexity: {metrics.get('avg_complexity', 0.0)}, "
            f"Max Loop Depth: {metrics.get('max_loop_depth', 0)}"
        ),
        "Findings:",
    ]
    for item in report.get("suggestions", []):
        lines.append(
            f"[{item['severity']}] Line {item['line']} - "
            f"{item['category']}: {item['message']} ({item['recommendation']})"
        )
    return "\n".join(lines)
