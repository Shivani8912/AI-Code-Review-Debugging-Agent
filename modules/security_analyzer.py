"""Static AST and pattern-based security vulnerability analyzer for Python code."""

import ast
import re

_SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}
_PENALTY = {"Critical": 30, "High": 20, "Medium": 10, "Low": 3}

_SECRET_VAR_RE = re.compile(
    r"(password|passwd|pwd|secret|api[_-]?key|token|access[_-]?key|private[_-]?key)",
    re.IGNORECASE,
)

_KNOWN_KEY_PATTERNS = [
    ("OpenAI-style API Key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("Groq API Key", re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Personal Access Token", re.compile(r"\bghp_[A-Za-z0-9]{20,}\b")),
]

_PLACEHOLDER_HINTS = ("example", "placeholder", "your_", "your-", "changeme", "dummy", "test", "xxxx")


def _mask_secret(value):
    """Mask a secret string so sensitive text is never leaked in reports."""
    if not value:
        return "***"
    if len(value) <= 6:
        return "***"
    return f"{value[:2]}***{value[-2:]}"


def _dotted_name(node):
    """Resolve a dotted call target name such as os.system or pickle.loads."""
    parts = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        return ".".join(reversed(parts))
    return ""


def _is_dynamic_string(node):
    """Return True if an expression dynamically constructs a string."""
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return True
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "format"
    ):
        return True
    return False


def _is_placeholder(value):
    lower = value.strip().lower()
    if not lower or lower.startswith("<") and lower.endswith(">"):
        return True
    return any(hint in lower for hint in _PLACEHOLDER_HINTS)


def _compute_risk_level(findings):
    severities = {f["severity"] for f in findings}
    if "Critical" in severities:
        return "Critical"
    if "High" in severities:
        return "High"
    if "Medium" in severities:
        return "Medium"
    if "Low" in severities:
        return "Low"
    return "Low"


def analyze_security(code):
    """
    Scan Python source code for common security vulnerabilities without executing it.

    Returns a dict with score, risk_level, summary, and findings.
    """
    empty_summary = {"total": 0, "critical": 0, "high": 0, "medium": 0, "low": 0}
    if not code or not code.strip():
        return {
            "score": 0,
            "risk_level": "Low",
            "summary": empty_summary,
            "findings": [{
                "category": "Input",
                "line": "-",
                "severity": "Info",
                "message": "No code provided for security analysis.",
                "recommendation": "Submit Python code to run security scanning.",
            }],
        }

    findings = []

    # Line-based checks for known secret key prefixes (always masked).
    for lineno, line in enumerate(code.splitlines(), start=1):
        for label, pattern in _KNOWN_KEY_PATTERNS:
            match = pattern.search(line)
            if match:
                findings.append({
                    "category": "Hardcoded Secret",
                    "line": lineno,
                    "severity": "Critical",
                    "message": (
                        f"Possible {label} detected ({_mask_secret(match.group(0))})."
                    ),
                    "recommendation": "Move secrets into environment variables or a secret manager.",
                })

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        findings.append({
            "category": "Syntax Error",
            "line": error.lineno,
            "severity": "High",
            "message": f"AST security checks skipped due to syntax error: {error.msg}",
            "recommendation": "Fix the syntax error and re-run security analysis.",
        })
        tree = None

    if tree is not None:
        # Build quick map of variable -> dynamic string expression for SQLi check.
        dynamic_vars = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and _is_dynamic_string(node.value):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        dynamic_vars.add(target.id)

        for node in ast.walk(tree):
            # Hardcoded secret assignments
            if isinstance(node, ast.Assign):
                if (
                    isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                    and len(node.value.value.strip()) >= 6
                    and not _is_placeholder(node.value.value)
                ):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and _SECRET_VAR_RE.search(target.id):
                            findings.append({
                                "category": "Hardcoded Secret",
                                "line": node.lineno,
                                "severity": "High",
                                "message": (
                                    f"Potential hardcoded secret assigned to '{target.id}' "
                                    f"({_mask_secret(node.value.value)})."
                                ),
                                "recommendation": "Load credentials via os.getenv() or a secrets manager.",
                            })

            # Dangerous function calls
            if isinstance(node, ast.Call):
                full_name = _dotted_name(node.func)

                if full_name in {"eval", "exec"}:
                    findings.append({
                        "category": "Code Injection",
                        "line": node.lineno,
                        "severity": "Critical",
                        "message": f"Use of '{full_name}()' allows arbitrary code execution.",
                        "recommendation": "Avoid dynamic execution; use ast.literal_eval() or safe parsers.",
                    })
                elif full_name == "compile":
                    findings.append({
                        "category": "Code Injection",
                        "line": node.lineno,
                        "severity": "Medium",
                        "message": "Dynamic code compilation via 'compile()' detected.",
                        "recommendation": "Ensure untrusted input is never passed to compile().",
                    })
                elif full_name in {"os.system", "os.popen"}:
                    findings.append({
                        "category": "Command Injection",
                        "line": node.lineno,
                        "severity": "Critical",
                        "message": f"Use of '{full_name}()' invokes a shell command directly.",
                        "recommendation": "Use subprocess.run() with an argument list and shell=False.",
                    })
                elif full_name.startswith("subprocess."):
                    for kw in node.keywords:
                        if (
                            kw.arg == "shell"
                            and isinstance(kw.value, ast.Constant)
                            and kw.value.value is True
                        ):
                            findings.append({
                                "category": "Command Injection",
                                "line": node.lineno,
                                "severity": "High",
                                "message": f"'{full_name}()' called with shell=True.",
                                "recommendation": "Pass command arguments as a list and set shell=False.",
                            })
                elif full_name in {"pickle.load", "pickle.loads", "marshal.load", "marshal.loads"}:
                    findings.append({
                        "category": "Insecure Deserialization",
                        "line": node.lineno,
                        "severity": "High",
                        "message": f"Unsafe deserialization via '{full_name}()'.",
                        "recommendation": "Use safe formats like JSON for untrusted data.",
                    })
                elif full_name == "yaml.load":
                    uses_safe_loader = any(
                        kw.arg == "Loader"
                        and _dotted_name(kw.value).endswith(("SafeLoader", "CSafeLoader"))
                        for kw in node.keywords
                    )
                    if not uses_safe_loader:
                        findings.append({
                            "category": "Insecure Deserialization",
                            "line": node.lineno,
                            "severity": "High",
                            "message": "yaml.load() called without SafeLoader.",
                            "recommendation": "Use yaml.safe_load() or specify Loader=yaml.SafeLoader.",
                        })
                elif full_name == "tempfile.mktemp":
                    findings.append({
                        "category": "Insecure Temp File",
                        "line": node.lineno,
                        "severity": "Medium",
                        "message": "tempfile.mktemp() is vulnerable to race conditions.",
                        "recommendation": "Use tempfile.NamedTemporaryFile() or tempfile.mkstemp().",
                    })
                elif full_name in {"hashlib.md5", "hashlib.sha1"}:
                    findings.append({
                        "category": "Weak Cryptography",
                        "line": node.lineno,
                        "severity": "Medium",
                        "message": f"Weak hash algorithm '{full_name}' detected.",
                        "recommendation": "Use SHA-256/SHA-512 for integrity, or bcrypt/argon2/scrypt for passwords.",
                    })

                # SQL injection heuristic
                if isinstance(node.func, ast.Attribute) and node.func.attr in {"execute", "executemany"}:
                    if node.args:
                        query_arg = node.args[0]
                        if _is_dynamic_string(query_arg) or (
                            isinstance(query_arg, ast.Name) and query_arg.id in dynamic_vars
                        ):
                            findings.append({
                                "category": "SQL Injection Risk",
                                "line": node.lineno,
                                "severity": "High",
                                "message": (
                                    f"Dynamic SQL query passed to '{node.func.attr}()'."
                                ),
                                "recommendation": "Use parameterized queries (e.g., placeholders '?' or '%s').",
                            })

                # Disabled TLS verification
                for kw in node.keywords:
                    if (
                        kw.arg == "verify"
                        and isinstance(kw.value, ast.Constant)
                        and kw.value.value is False
                    ):
                        findings.append({
                            "category": "Insecure TLS",
                            "line": node.lineno,
                            "severity": "High",
                            "message": "TLS certificate verification disabled (verify=False).",
                            "recommendation": "Keep SSL/TLS verification enabled in production.",
                        })

                # Binding to 0.0.0.0
                if isinstance(node.func, ast.Attribute) and node.func.attr == "bind":
                    if (
                        node.args
                        and isinstance(node.args[0], ast.Tuple)
                        and node.args[0].elts
                        and isinstance(node.args[0].elts[0], ast.Constant)
                        and node.args[0].elts[0].value == "0.0.0.0"
                    ):
                        findings.append({
                            "category": "Network Exposure",
                            "line": node.lineno,
                            "severity": "Low",
                            "message": "Socket binds to all network interfaces ('0.0.0.0').",
                            "recommendation": "Bind to '127.0.0.1' unless external exposure is intentional.",
                        })

            if isinstance(node, ast.Assert):
                findings.append({
                    "category": "Assert in Logic",
                    "line": node.lineno,
                    "severity": "Low",
                    "message": "'assert' statements are removed when Python runs with '-O'.",
                    "recommendation": "Use explicit 'if ...: raise ValueError(...)' for runtime checks.",
                })

    findings.sort(
        key=lambda f: (
            _SEVERITY_ORDER.get(f["severity"], 9),
            f["line"] if isinstance(f["line"], int) else 0,
        )
    )

    real_findings = [f for f in findings if f["severity"] != "Info"]
    summary = {
        "total": len(real_findings),
        "critical": sum(1 for f in real_findings if f["severity"] == "Critical"),
        "high": sum(1 for f in real_findings if f["severity"] == "High"),
        "medium": sum(1 for f in real_findings if f["severity"] == "Medium"),
        "low": sum(1 for f in real_findings if f["severity"] == "Low"),
    }

    penalty = sum(_PENALTY.get(f["severity"], 0) for f in real_findings)
    score = max(0, min(100, 100 - penalty))
    risk_level = _compute_risk_level(real_findings)

    if not findings:
        findings.append({
            "category": "Clean",
            "line": "-",
            "severity": "Info",
            "message": "No common static security vulnerabilities detected.",
            "recommendation": "Continue following secure coding practices and review dependencies.",
        })

    return {
        "score": score,
        "risk_level": risk_level,
        "summary": summary,
        "findings": findings,
    }


def format_security_report(report):
    """Format security findings into a plain-text report."""
    if not report:
        return "No security report available."

    summary = report.get("summary", {})
    lines = [
        f"Security Score: {report.get('score', 0)} / 100 (Risk Level: {report.get('risk_level', 'Low')})",
        (
            f"Total: {summary.get('total', 0)} | "
            f"Critical: {summary.get('critical', 0)} | "
            f"High: {summary.get('high', 0)} | "
            f"Medium: {summary.get('medium', 0)} | "
            f"Low: {summary.get('low', 0)}"
        ),
        "Findings:",
    ]
    for item in report.get("findings", []):
        lines.append(
            f"[{item['severity']}] Line {item['line']} - "
            f"{item['category']}: {item['message']} ({item['recommendation']})"
        )
    return "\n".join(lines)
