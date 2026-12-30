"""Debugging helpers: traceback parsing, context extraction, and diff generation."""

import ast
import difflib
import re

from modules.bug_detector import detect_bugs, format_bug_report

_FRAME_RE = re.compile(r'File "([^"]+)", line (\d+)(?:, in ([^\s]+))?')
_EXC_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_\.]*(?:Error|Exception|Warning|Exit|Interrupt)?):\s*(.+)$")


def parse_traceback(error_text):
    """
    Parse a Python traceback or single-line error message.

    Returns a dict with keys: exception_type, message, line_number, frames, raw.
    """
    raw = (error_text or "").strip()
    if not raw:
        return {
            "exception_type": "",
            "message": "",
            "line_number": None,
            "frames": [],
            "raw": "",
        }

    frames = []
    for match in _FRAME_RE.finditer(raw):
        frames.append({
            "file": match.group(1),
            "line": int(match.group(2)),
            "function": match.group(3) or "<module>",
        })

    exception_type = ""
    message = ""
    for line in reversed(raw.splitlines()):
        stripped = line.strip()
        if not stripped:
            continue
        exc_match = _EXC_RE.match(stripped)
        if exc_match:
            exception_type = exc_match.group(1)
            message = exc_match.group(2).strip()
            break
        if not message:
            message = stripped

    line_number = frames[-1]["line"] if frames else None
    if line_number is None:
        line_match = re.search(r"\bline\s+(\d+)\b", raw, re.IGNORECASE)
        if line_match:
            line_number = int(line_match.group(1))

    return {
        "exception_type": exception_type or "Unknown Error",
        "message": message,
        "line_number": line_number,
        "frames": frames,
        "raw": raw,
    }


def get_error_context_lines(code, line_number, window=3):
    """Return a numbered snippet centered on line_number, or empty string."""
    if not code or not isinstance(line_number, int) or line_number < 1:
        return ""

    lines = code.splitlines()
    if line_number > len(lines):
        return ""

    start = max(1, line_number - window)
    end = min(len(lines), line_number + window)
    snippet = []
    for idx in range(start, end + 1):
        marker = ">>" if idx == line_number else "  "
        snippet.append(f"{marker} {idx:4d} | {lines[idx - 1]}")
    return "\n".join(snippet)


def prepare_debug_context(code, error_text=""):
    """
    Combine static bug detection, syntax check, and parsed traceback details
    into a structured diagnostic report.
    """
    bugs = detect_bugs(code)
    parsed_error = parse_traceback(error_text)

    syntax_line = None
    syntax_error = ""
    if code and code.strip():
        try:
            ast.parse(code)
        except SyntaxError as err:
            syntax_line = err.lineno
            syntax_error = f"SyntaxError at line {err.lineno}: {err.msg}"

    focus_line = parsed_error["line_number"] or syntax_line
    if focus_line is None:
        for bug in bugs:
            if isinstance(bug, dict) and bug.get("severity") == "High" and isinstance(bug.get("line"), int):
                focus_line = bug["line"]
                break

    snippet = get_error_context_lines(code, focus_line)

    sections = []
    if syntax_error:
        sections.append(f"Syntax Check:\n{syntax_error}")
    if parsed_error["raw"]:
        sections.append(
            "Parsed Error:\n"
            f"Type: {parsed_error['exception_type']}\n"
            f"Line: {parsed_error['line_number'] or 'Unknown'}\n"
            f"Message: {parsed_error['message']}"
        )
    sections.append(f"Static Bug Report:\n{format_bug_report(bugs)}")
    if snippet:
        sections.append(f"Code Around Line {focus_line}:\n{snippet}")

    return {
        "parsed_error": parsed_error,
        "syntax_error": syntax_error,
        "focus_line": focus_line,
        "context_snippet": snippet,
        "bugs": bugs,
        "report_text": "\n\n".join(sections),
    }


def extract_python_code(text):
    """Extract the first fenced Python code block from an LLM response."""
    if not text:
        return ""

    py_match = re.search(r"```python\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if py_match:
        return py_match.group(1).strip()

    any_match = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if any_match:
        return any_match.group(1).strip()

    return ""


def generate_unified_diff(original_code, fixed_code, filename="code.py"):
    """Generate a unified diff between original_code and fixed_code."""
    if not original_code or not fixed_code:
        return ""

    diff = difflib.unified_diff(
        original_code.splitlines(keepends=True),
        fixed_code.splitlines(keepends=True),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
    )
    return "".join(diff).strip()
