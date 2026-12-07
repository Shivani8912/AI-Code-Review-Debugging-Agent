
# File: modules/code_reviewer.py

import io
from contextlib import redirect_stdout

import pycodestyle


def check_pep8(code):
    """
    Check Python code against PEP 8 standards.
    """

    if not code or not code.strip():
        return "No code provided for PEP 8 checking."

    output = io.StringIO()

    try:
        with redirect_stdout(output):

            checker = pycodestyle.Checker(
                lines=code.splitlines(True)
            )

            checker.check_all()

        result = output.getvalue().strip()

        if result:
            return result

        return "No PEP 8 violations found."

    except Exception as error:
        return f"PEP 8 checking failed: {error}"


def get_code_quality_report(code):
    """
    Generate a basic code quality report.
    """

    if not code or not code.strip():
        return {
            "lines": 0,
            "functions": 0,
            "classes": 0,
            "comments": 0
        }

    return {
        "lines": len(code.splitlines()),
        "functions": sum(
            1 for line in code.splitlines()
            if line.strip().startswith("def ")
        ),
        "classes": sum(
            1 for line in code.splitlines()
            if line.strip().startswith("class ")
        ),
        "comments": sum(
            1 for line in code.splitlines()
            if line.strip().startswith("#")
        )
    }
