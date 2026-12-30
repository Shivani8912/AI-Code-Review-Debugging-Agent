"""Static AST-based bug detection for Python source code."""

import ast
import builtins

BUILTIN_NAMES = set(dir(builtins)) | {"__name__", "__file__", "__doc__", "__package__"}

SEVERITY_ORDER = {
    "High": 0,
    "Medium": 1,
    "Low": 2,
    "Info": 3,
}


def _collect_target_names(target):
    """Recursively collect variable names bound by an assignment target."""
    names = []
    if isinstance(target, ast.Name):
        names.append((target.id, target.lineno))
    elif isinstance(target, (ast.Tuple, ast.List)):
        for elt in target.elts:
            names.extend(_collect_target_names(elt))
    elif isinstance(target, ast.Starred):
        names.extend(_collect_target_names(target.value))
    return names


def _is_zero_constant(node):
    """Return True if an AST node represents the numeric literal zero."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return not isinstance(node.value, bool) and node.value == 0
    if (
        isinstance(node, ast.UnaryOp)
        and isinstance(node.op, (ast.UAdd, ast.USub))
        and _is_zero_constant(node.operand)
    ):
        return True
    return False


def _iter_stmt_expressions(stmt):
    """Yield expression nodes owned directly by stmt (skipping nested stmt bodies)."""
    stack = []
    for child in ast.iter_child_nodes(stmt):
        if isinstance(child, ast.expr):
            stack.append(child)
    while stack:
        node = stack.pop()
        yield node
        for child in ast.iter_child_nodes(node):
            if not isinstance(child, ast.stmt):
                stack.append(child)


def _detect_division_by_zero(tree):
    """Detect division, floor division, or modulo by literal or assigned zero."""
    bugs = []

    def scan_block(stmts, zero_vars):
        local_zeros = set(zero_vars)
        for stmt in stmts:
            # Check expressions owned directly by this statement.
            for node in _iter_stmt_expressions(stmt):
                if isinstance(node, ast.BinOp) and isinstance(
                    node.op, (ast.Div, ast.FloorDiv, ast.Mod)
                ):
                    op_name = {
                        ast.Div: "Division",
                        ast.FloorDiv: "Floor division",
                        ast.Mod: "Modulo",
                    }[type(node.op)]

                    if _is_zero_constant(node.right):
                        bugs.append({
                            "type": "Potential Runtime Error",
                            "line": node.lineno,
                            "message": f"{op_name} by zero detected.",
                            "severity": "High",
                        })
                    elif (
                        isinstance(node.right, ast.Name)
                        and node.right.id in local_zeros
                    ):
                        bugs.append({
                            "type": "Potential Runtime Error",
                            "line": node.lineno,
                            "message": (
                                f"{op_name} by variable '{node.right.id}' "
                                "which is assigned 0."
                            ),
                            "severity": "High",
                        })

            # Update tracked zero-valued variables conservatively.
            if isinstance(stmt, ast.Assign):
                is_zero = _is_zero_constant(stmt.value)
                for target in stmt.targets:
                    for name, _ in _collect_target_names(target):
                        if is_zero:
                            local_zeros.add(name)
                        else:
                            local_zeros.discard(name)
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                if stmt.value is not None:
                    if _is_zero_constant(stmt.value):
                        local_zeros.add(stmt.target.id)
                    else:
                        local_zeros.discard(stmt.target.id)
            elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
                local_zeros.discard(stmt.target.id)
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Function body starts a fresh scope without assuming caller values.
                scan_block(stmt.body, set())
            elif isinstance(stmt, ast.ClassDef):
                scan_block(stmt.body, set())
            elif isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.While)):
                # Scan branches independently so conditional zero reassignment
                # does not leak into sibling branches.
                scan_block(stmt.body, local_zeros)
                if stmt.orelse:
                    scan_block(stmt.orelse, local_zeros)
            elif isinstance(stmt, ast.Try):
                scan_block(stmt.body, local_zeros)
                for handler in stmt.handlers:
                    scan_block(handler.body, local_zeros)
                if stmt.orelse:
                    scan_block(stmt.orelse, local_zeros)
                if stmt.finalbody:
                    scan_block(stmt.finalbody, local_zeros)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                scan_block(stmt.body, local_zeros)

    scan_block(tree.body, set())
    return bugs


def _detect_comparison_issues(tree):
    """Detect common comparison mistakes (== None, == True/False, is literal)."""
    bugs = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue
        for op, comparator in zip(node.ops, node.comparators):
            operands = [node.left, comparator]
            if isinstance(op, (ast.Eq, ast.NotEq)):
                suggestion = "is None" if isinstance(op, ast.Eq) else "is not None"
                if any(
                    isinstance(item, ast.Constant) and item.value is None
                    for item in operands
                ):
                    bugs.append({
                        "type": "Code Quality Issue",
                        "line": node.lineno,
                        "message": (
                            f"Use '{suggestion}' instead of equality comparison with None."
                        ),
                        "severity": "Low",
                    })
                elif any(
                    isinstance(item, ast.Constant) and isinstance(item.value, bool)
                    for item in operands
                ):
                    bugs.append({
                        "type": "Code Quality Issue",
                        "line": node.lineno,
                        "message": (
                            "Avoid comparing directly to True/False; "
                            "use truthiness or 'is True'/'is False'."
                        ),
                        "severity": "Low",
                    })
            elif isinstance(op, (ast.Is, ast.IsNot)):
                for item in operands:
                    if isinstance(item, ast.Constant) and isinstance(
                        item.value, (int, float, str, bytes)
                    ) and not isinstance(item.value, bool):
                        bugs.append({
                            "type": "Logical Error Risk",
                            "line": node.lineno,
                            "message": (
                                f"Using 'is'/'is not' with literal {item.value!r} "
                                "checks identity instead of equality."
                            ),
                            "severity": "Medium",
                        })
                        break
    return bugs


def _detect_mutable_defaults(tree):
    """Detect mutable default argument values in function definitions."""
    bugs = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        defaults = list(node.args.defaults) + [
            d for d in node.args.kw_defaults if d is not None
        ]
        for default in defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                bugs.append({
                    "type": "Mutable Default Argument",
                    "line": default.lineno,
                    "message": (
                        f"Function '{node.name}' uses a mutable default argument; "
                        "default to None and initialize inside the function."
                    ),
                    "severity": "Medium",
                })
            elif (
                isinstance(default, ast.Call)
                and isinstance(default.func, ast.Name)
                and default.func.id in {"list", "dict", "set"}
            ):
                bugs.append({
                    "type": "Mutable Default Argument",
                    "line": default.lineno,
                    "message": (
                        f"Function '{node.name}' uses '{default.func.id}()' as a "
                        "mutable default argument; default to None instead."
                    ),
                    "severity": "Medium",
                })
    return bugs


def _detect_bare_except(tree):
    """Detect bare except clauses that swallow all exceptions including KeyboardInterrupt."""
    bugs = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            bugs.append({
                "type": "Broad Exception Handling",
                "line": node.lineno,
                "message": (
                    "Bare 'except:' catches system-exiting exceptions; "
                    "catch a specific exception (e.g., 'except Exception:')."
                ),
                "severity": "Medium",
            })
    return bugs


def _detect_unreachable_code(tree):
    """Detect statements that appear after return/break/continue/raise in a block."""
    bugs = []
    terminators = (ast.Return, ast.Break, ast.Continue, ast.Raise)

    def check_body(stmts):
        for idx, stmt in enumerate(stmts):
            if isinstance(stmt, terminators) and idx < len(stmts) - 1:
                next_stmt = stmts[idx + 1]
                bugs.append({
                    "type": "Unreachable Code",
                    "line": next_stmt.lineno,
                    "message": (
                        f"Statement after '{stmt.__class__.__name__.lower()}' "
                        "will never execute."
                    ),
                    "severity": "Medium",
                })
                break

    for node in ast.walk(tree):
        for attr in ("body", "orelse", "finalbody"):
            body = getattr(node, attr, None)
            if isinstance(body, list) and body and isinstance(body[0], ast.stmt):
                check_body(body)
        if isinstance(node, ast.ExceptHandler):
            check_body(node.body)
    return bugs


def _collect_loaded_names(node):
    """Collect names loaded anywhere inside a subtree, skipping nested defs bodies."""
    loaded = set()
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, ast.Name) and isinstance(current.ctx, ast.Load):
            loaded.add(current.id)
        for child in ast.iter_child_nodes(current):
            stack.append(child)
    return loaded


def _analyze_scopes(tree):
    """Perform scope-aware checks for unused and undefined variables."""
    bugs = []

    def gather_bindings(stmts):
        """Return (assigned_map, all_bound_names) directly inside a scope."""
        assigned = {}
        bound = set()

        def visit_stmt(stmt):
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    for name, lineno in _collect_target_names(target):
                        bound.add(name)
                        assigned.setdefault(name, lineno)
            elif isinstance(stmt, ast.AnnAssign):
                if isinstance(stmt.target, ast.Name) and stmt.value is not None:
                    bound.add(stmt.target.id)
                    assigned.setdefault(stmt.target.id, stmt.target.lineno)
                elif isinstance(stmt.target, ast.Name):
                    bound.add(stmt.target.id)
            elif isinstance(stmt, ast.AugAssign):
                if isinstance(stmt.target, ast.Name):
                    bound.add(stmt.target.id)
            elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
                for alias in stmt.names:
                    if alias.name == "*":
                        bound.add("*")
                    else:
                        bound.add(alias.asname or alias.name.split(".")[0])
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.add(stmt.name)
                return  # Do not descend into nested scope bindings.
            elif isinstance(stmt, (ast.For, ast.AsyncFor)):
                for name, lineno in _collect_target_names(stmt.target):
                    bound.add(name)
                    assigned.setdefault(name, lineno)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                for item in stmt.items:
                    if item.optional_vars is not None:
                        for name, lineno in _collect_target_names(item.optional_vars):
                            bound.add(name)
                            assigned.setdefault(name, lineno)
            elif isinstance(stmt, ast.ExceptHandler):
                if stmt.name:
                    bound.add(stmt.name)

            # Check walrus operators inside expressions of this statement.
            for child in ast.iter_child_nodes(stmt):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    bound.add(child.name)
                elif isinstance(child, ast.stmt):
                    visit_stmt(child)
                elif isinstance(child, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Lambda)):
                    continue
                else:
                    for sub in ast.walk(child):
                        if isinstance(sub, ast.NamedExpr) and isinstance(sub.target, ast.Name):
                            bound.add(sub.target.id)
                            assigned.setdefault(sub.target.id, sub.target.lineno)

        for stmt in stmts:
            visit_stmt(stmt)
        return assigned, bound

    def has_star_import(stmts):
        for stmt in stmts:
            if isinstance(stmt, ast.ImportFrom):
                if any(alias.name == "*" for alias in stmt.names):
                    return True
        return False

    def collect_scope_loads(stmts, comp_targets=None):
        """Return list of (name, lineno) loaded in this scope (excluding nested defs)."""
        loads = []
        active_comp = set(comp_targets or ())

        def walk_expr(expr, local_names):
            if isinstance(expr, ast.Name) and isinstance(expr.ctx, ast.Load):
                if expr.id not in local_names:
                    loads.append((expr.id, expr.lineno))
                return
            if isinstance(expr, ast.Lambda):
                args = (
                    [a.arg for a in expr.args.posonlyargs]
                    + [a.arg for a in expr.args.args]
                    + [a.arg for a in expr.args.kwonlyargs]
                )
                if expr.args.vararg:
                    args.append(expr.args.vararg.arg)
                if expr.args.kwarg:
                    args.append(expr.args.kwarg.arg)
                for default in list(expr.args.defaults) + [
                    d for d in expr.args.kw_defaults if d is not None
                ]:
                    walk_expr(default, local_names)
                walk_expr(expr.body, local_names | set(args))
                return
            if isinstance(expr, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                comp_locals = set(local_names)
                for gen in expr.generators:
                    walk_expr(gen.iter, comp_locals)
                    for name, _ in _collect_target_names(gen.target):
                        comp_locals.add(name)
                    for if_clause in gen.ifs:
                        walk_expr(if_clause, comp_locals)
                if isinstance(expr, ast.DictComp):
                    walk_expr(expr.key, comp_locals)
                    walk_expr(expr.value, comp_locals)
                else:
                    walk_expr(expr.elt, comp_locals)
                return
            for child in ast.iter_child_nodes(expr):
                walk_expr(child, local_names)

        def walk_stmt(stmt):
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for dec in stmt.decorator_list:
                    walk_expr(dec, active_comp)
                for default in list(stmt.args.defaults) + [
                    d for d in stmt.args.kw_defaults if d is not None
                ]:
                    walk_expr(default, active_comp)
                return
            if isinstance(stmt, ast.ClassDef):
                for dec in stmt.decorator_list:
                    walk_expr(dec, active_comp)
                for base in stmt.bases:
                    walk_expr(base, active_comp)
                for kw in stmt.keywords:
                    walk_expr(kw.value, active_comp)
                return
            for child in ast.iter_child_nodes(stmt):
                if isinstance(child, ast.stmt):
                    walk_stmt(child)
                else:
                    walk_expr(child, active_comp)

        for stmt in stmts:
            walk_stmt(stmt)
        return loads

    def collect_all_loads_including_nested(stmts):
        loaded = set()
        for stmt in stmts:
            loaded.update(_collect_loaded_names(stmt))
        return loaded

    def check_scope(stmts, outer_names, is_module=False, star_import=False):
        assigned, bound = gather_bindings(stmts)
        star_here = star_import or has_star_import(stmts)
        visible = outer_names | bound
        if "*" in visible:
            star_here = True

        # Unused variable check (skip module-level constants/public names only if _ prefixed?
        # Keep simple & consistent with existing detector, skipping '_' prefixed names.)
        loaded_anywhere = collect_all_loads_including_nested(stmts)
        for name, lineno in assigned.items():
            if name.startswith("_"):
                continue
            if name not in loaded_anywhere:
                bugs.append({
                    "type": "Unused Variable",
                    "line": lineno,
                    "message": f"Variable '{name}' is assigned but never used.",
                    "severity": "Low",
                })

        # Undefined variable check within this scope.
        if not star_here:
            reported_undefined = set()
            for name, lineno in collect_scope_loads(stmts):
                if name not in visible and name not in reported_undefined:
                    reported_undefined.add(name)
                    bugs.append({
                        "type": "Undefined Variable",
                        "line": lineno,
                        "message": f"Name '{name}' may be undefined in this scope.",
                        "severity": "High",
                    })

        # Recurse into direct child function/class scopes (including inside
        # control-flow blocks, without double-visiting deeper nested scopes).
        def find_child_scopes(nodes):
            for node in nodes:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    yield node
                else:
                    for attr in ("body", "orelse", "finalbody"):
                        body = getattr(node, attr, None)
                        if isinstance(body, list) and body and isinstance(body[0], ast.stmt):
                            yield from find_child_scopes(body)
                    handlers = getattr(node, "handlers", None)
                    if handlers:
                        for handler in handlers:
                            yield from find_child_scopes(handler.body)

        for child_scope in find_child_scopes(stmts):
            if isinstance(child_scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
                param_names = (
                    [a.arg for a in child_scope.args.posonlyargs]
                    + [a.arg for a in child_scope.args.args]
                    + [a.arg for a in child_scope.args.kwonlyargs]
                )
                if child_scope.args.vararg:
                    param_names.append(child_scope.args.vararg.arg)
                if child_scope.args.kwarg:
                    param_names.append(child_scope.args.kwarg.arg)
                check_scope(
                    child_scope.body,
                    visible | set(param_names),
                    is_module=False,
                    star_import=star_here,
                )
            else:
                check_scope(
                    child_scope.body,
                    visible,
                    is_module=False,
                    star_import=star_here,
                )

    check_scope(tree.body, BUILTIN_NAMES, is_module=True, star_import=False)
    return bugs


def detect_bugs(code):
    """
    Detect common bugs in Python source code using AST static analysis.

    Returns a list of issue dicts with keys: type, line, message, severity.
    """
    if not code or not code.strip():
        return [{
            "type": "No Code Provided",
            "line": "-",
            "message": "No code provided for bug detection.",
            "severity": "Info",
        }]

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return [{
            "type": "Syntax Error",
            "line": error.lineno,
            "message": error.msg,
            "severity": "High",
        }]

    bugs = []
    bugs.extend(_detect_division_by_zero(tree))
    bugs.extend(_analyze_scopes(tree))
    bugs.extend(_detect_mutable_defaults(tree))
    bugs.extend(_detect_bare_except(tree))
    bugs.extend(_detect_comparison_issues(tree))
    bugs.extend(_detect_unreachable_code(tree))

    if not bugs:
        return [{
            "type": "No Common Bugs Found",
            "line": "-",
            "message": "No common issues were detected by the static bug detector.",
            "severity": "Info",
        }]

    bugs.sort(key=lambda b: (SEVERITY_ORDER.get(b["severity"], 9), b["line"] if isinstance(b["line"], int) else 0))
    return bugs


def get_bug_summary(bugs):
    """Return severity counts for a list of bug findings."""
    summary = {"total": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    for bug in bugs or []:
        if not isinstance(bug, dict):
            continue
        severity = bug.get("severity", "Info").lower()
        if bug.get("type") in {"No Common Bugs Found", "No Code Provided"}:
            continue
        summary["total"] += 1
        if severity in summary:
            summary[severity] += 1
    return summary


def format_bug_report(bugs):
    """Format bug findings into a plain-text report for AI prompts or display."""
    if not bugs:
        return "No common bugs found."
    lines = []
    for bug in bugs:
        if isinstance(bug, dict):
            lines.append(
                f"[{bug['severity']}] Line {bug['line']} - "
                f"{bug['type']}: {bug['message']}"
            )
        else:
            lines.append(str(bug))
    return "\n".join(lines)
