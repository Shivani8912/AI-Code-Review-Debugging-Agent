"""Report aggregation, overall code health scoring, and Markdown/JSON export."""

from datetime import datetime, timezone
import json

from modules.bug_detector import format_bug_report, get_bug_summary
from modules.optimizer import format_optimization_report
from modules.security_analyzer import format_security_report


def _grade_for_score(score):
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def _pep8_score(pep8_report):
    """Derive a 0-100 style score from pycodestyle output."""
    if not pep8_report:
        return None
    stripped = pep8_report.strip()
    if stripped == "No PEP 8 violations found.":
        return 100
    if stripped.startswith(("No code provided", "PEP 8 checking failed")):
        return None
    issues = [line for line in stripped.splitlines() if line.strip()]
    return max(0, 100 - len(issues) * 3)


def _bug_score(bug_findings):
    """Derive a 0-100 bug score from static bug findings."""
    if not bug_findings:
        return None
    summary = get_bug_summary(bug_findings)
    penalty = summary["high"] * 20 + summary["medium"] * 10 + summary["low"] * 3
    return max(0, 100 - penalty)


def calculate_health_score(
    pep8_report="",
    bug_findings=None,
    optimization_report=None,
    security_report=None,
):
    """
    Compute a weighted overall Code Health Score (0-100) from completed checks.

    Returns a dict with overall, grade, and component scores.
    """
    components = {}
    weights = {
        "bugs": 0.30,
        "security": 0.30,
        "optimization": 0.20,
        "pep8": 0.20,
    }

    p_score = _pep8_score(pep8_report)
    if p_score is not None:
        components["pep8"] = p_score

    b_score = _bug_score(bug_findings)
    if b_score is not None:
        components["bugs"] = b_score

    if isinstance(optimization_report, dict) and "score" in optimization_report:
        components["optimization"] = max(0, min(100, int(optimization_report["score"])))

    if isinstance(security_report, dict) and "score" in security_report:
        components["security"] = max(0, min(100, int(security_report["score"])))

    if not components:
        return {"overall": None, "grade": "N/A", "components": {}}

    total_weight = sum(weights[name] for name in components)
    weighted = sum(components[name] * weights[name] for name in components) / total_weight
    overall = int(round(weighted))
    return {
        "overall": overall,
        "grade": _grade_for_score(overall),
        "components": components,
    }


def build_report_payload(
    file_name="Pasted Code",
    code_stats=None,
    quality_metrics=None,
    pep8_report="",
    analysis_result="",
    review_result="",
    bug_findings=None,
    bug_ai_result="",
    debug_ai_result="",
    optimization_report=None,
    optimization_ai_result="",
    security_report=None,
    security_ai_result="",
):
    """Aggregate all completed analysis results into a JSON-serializable dict."""
    health = calculate_health_score(
        pep8_report=pep8_report,
        bug_findings=bug_findings,
        optimization_report=optimization_report,
        security_report=security_report,
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "file_name": file_name or "Pasted Code",
        "health_score": health,
        "code_statistics": code_stats or {},
        "quality_metrics": quality_metrics or {},
        "pep8_report": pep8_report or "",
        "ai_analysis": analysis_result or "",
        "ai_review": review_result or "",
        "bug_detection": {
            "summary": get_bug_summary(bug_findings) if bug_findings else {},
            "findings": bug_findings or [],
            "ai_report": bug_ai_result or "",
        },
        "ai_debugging": debug_ai_result or "",
        "optimization": {
            "static_report": optimization_report or {},
            "ai_report": optimization_ai_result or "",
        },
        "security": {
            "static_report": security_report or {},
            "ai_report": security_ai_result or "",
        },
    }


def generate_markdown_report(payload):
    """Render an aggregated report payload into a Markdown document."""
    health = payload.get("health_score", {})
    overall = health.get("overall")
    score_display = f"{overall}/100 (Grade {health.get('grade', 'N/A')})" if overall is not None else "Not yet scored"

    lines = [
        "# AI Code Review & Debugging Report",
        "",
        f"- **File:** `{payload.get('file_name', 'Pasted Code')}`",
        f"- **Generated (UTC):** {payload.get('generated_at', '')}",
        f"- **Overall Code Health:** **{score_display}**",
        "",
    ]

    components = health.get("components", {})
    if components:
        lines.extend(["## Health Score Breakdown", "", "| Check | Score |", "| --- | --- |"])
        for name, value in components.items():
            lines.append(f"| {name.capitalize()} | {value}/100 |")
        lines.append("")

    stats = payload.get("code_statistics")
    if stats:
        lines.extend([
            "## Code Statistics",
            "",
            f"- Lines: {stats.get('lines', 0)}",
            f"- Characters: {stats.get('characters', 0)}",
            f"- Words: {stats.get('words', 0)}",
            "",
        ])

    quality = payload.get("quality_metrics")
    if quality and any(quality.values()):
        lines.extend([
            "## Code Quality Metrics",
            "",
            f"- Functions: {quality.get('functions', 0)}",
            f"- Classes: {quality.get('classes', 0)}",
            f"- Comments: {quality.get('comments', 0)}",
            "",
        ])

    if payload.get("pep8_report"):
        lines.extend(["## PEP 8 Check", "", "```text", payload["pep8_report"], "```", ""])

    bugs = payload.get("bug_detection", {})
    if bugs.get("findings"):
        lines.extend(["## Static Bug Detection", "", "```text", format_bug_report(bugs["findings"]), "```", ""])
    if bugs.get("ai_report"):
        lines.extend(["### AI Bug Analysis", "", bugs["ai_report"], ""])

    opt = payload.get("optimization", {})
    if opt.get("static_report"):
        lines.extend([
            "## Code Optimization Analysis",
            "",
            "```text",
            format_optimization_report(opt["static_report"]),
            "```",
            "",
        ])
    if opt.get("ai_report"):
        lines.extend(["### AI Refactoring Report", "", opt["ai_report"], ""])

    sec = payload.get("security", {})
    if sec.get("static_report"):
        lines.extend([
            "## Security Vulnerability Analysis",
            "",
            "```text",
            format_security_report(sec["static_report"]),
            "```",
            "",
        ])
    if sec.get("ai_report"):
        lines.extend(["### AI Security Remediation Report", "", sec["ai_report"], ""])

    if payload.get("ai_analysis"):
        lines.extend(["## AI Code Analysis", "", payload["ai_analysis"], ""])

    if payload.get("ai_review"):
        lines.extend(["## AI Code Review", "", payload["ai_review"], ""])

    if payload.get("ai_debugging"):
        lines.extend(["## AI Debugging & Fix", "", payload["ai_debugging"], ""])

    return "\n".join(lines).strip() + "\n"


def generate_json_report(payload):
    """Serialize an aggregated report payload into formatted JSON."""
    return json.dumps(payload, indent=2)
