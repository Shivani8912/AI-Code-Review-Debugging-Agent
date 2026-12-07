
import ast
import re


def detect_bugs(code):
    """
    Detect common bugs in Python source code.
    """

    bugs = []

    # 1. Check for empty code
    if not code or not code.strip():
        return ["No code provided for bug detection."]

    # 2. Check syntax errors
    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        bugs.append({
            "type": "Syntax Error",
            "line": error.lineno,
            "message": error.msg,
            "severity": "High"
        })

        return bugs

    # 3. Detect division by zero
    for node in ast.walk(tree):

        if isinstance(node, ast.BinOp):

            if isinstance(node.op, ast.Div):
                if (
                    isinstance(node.right, ast.Constant)
                    and node.right.value == 0
                ):
                    bugs.append({
                        "type": "Potential Runtime Error",
                        "line": node.lineno,
                        "message": "Division by zero detected.",
                        "severity": "High"
                    })

    # 4. Detect unused variables
    assigned = {}

    for node in ast.walk(tree):

        if isinstance(node, ast.Assign):

            for target in node.targets:

                if isinstance(target, ast.Name):
                    assigned[target.id] = target.lineno

    for variable, line in assigned.items():

        if len(re.findall(
            rf"\b{re.escape(variable)}\b",
            code
        )) == 1:

            bugs.append({
                "type": "Unused Variable",
                "line": line,
                "message": f"Variable '{variable}' is assigned but never used.",
                "severity": "Low"
            })

    # 5. Detect comparison mistakes
    for node in ast.walk(tree):

        if isinstance(node, ast.Compare):

            if (
                len(node.ops) == 1
                and isinstance(node.ops[0], ast.Eq)
                and isinstance(node.left, ast.Constant)
                and node.left.value is None
            ):
                bugs.append({
                    "type": "Code Quality Issue",
                    "line": node.lineno,
                    "message": "Use 'is None' instead of '== None'.",
                    "severity": "Low"
                })

    if not bugs:
        bugs.append({
            "type": "No Common Bugs Found",
            "line": "-",
            "message": "No common issues were detected by the basic bug detector.",
            "severity": "Info"
        })

    return bugs
