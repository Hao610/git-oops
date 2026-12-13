"""
Git-Oops v1.3.1 — Pillar 9: PR & Compliance Report Export (git-oops --export-report)
Generates ready-to-paste Markdown (for GitHub PR descriptions) or JSON reports
from the unified quality audit output.
"""

import json
import datetime
from typing import Dict, Any


def _severity_emoji(sev: str) -> str:
    return {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🔵"}.get(sev, "⚪")


def _dimension_status(passed: bool) -> str:
    return "✅ PASS" if passed else "❌ FAIL"


def export_as_markdown(report: Dict[str, Any], repo_name: str = "git-oops") -> str:
    """Format audit report as GitHub PR-ready Markdown."""
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    passed = report.get("passed", False)
    summary = report.get("summary", {})
    dimensions = report.get("dimensions", {})
    violations = report.get("violations", [])
    version = report.get("version", "1.3.1")

    icon = "✅" if passed else "❌"
    overall = "PASSED" if passed else "FAILED"

    lines = [
        f"## {icon} git-oops v{version} Code Quality Audit — **{overall}**",
        f"> Generated: {ts} | Elapsed: {report.get('elapsed_s', '?')}s",
        "",
        "### Dimension Scorecard",
        "",
        "| Dimension | Status | Issues |",
        "|-----------|--------|--------|",
    ]

    for dim_name, dim_data in dimensions.items():
        status = _dimension_status(dim_data.get("passed", False))
        count = dim_data.get("violations", 0)
        lines.append(f"| {dim_name} | {status} | {count} |")

    lines += [
        "",
        "### Violation Summary",
        "",
        f"| Severity | Count |",
        f"|----------|-------|",
        f"| 🔴 Critical | {summary.get('critical', 0)} |",
        f"| 🟠 High     | {summary.get('high', 0)} |",
        f"| 🟡 Medium   | {summary.get('medium', 0)} |",
        f"| 🔵 Low      | {summary.get('low', 0)} |",
        "",
    ]

    # Blocking violations section
    critical_high = [v for v in violations if v.get("severity") in ("CRITICAL", "HIGH")]
    if critical_high:
        lines.append("### Blocking Violations")
        lines.append("")
        for v in critical_high[:25]:
            sev = v.get("severity", "?")
            emoji = _severity_emoji(sev)
            file_ref = f"`{v.get('file', '?')}:{v.get('line', '?')}`"
            rule = v.get("rule", "unknown")
            msg = v.get("msg", "")
            lines.append(f"- {emoji} **[{sev}]** `{rule}` at {file_ref}")
            lines.append(f"  > {msg[:200]}")
            lines.append("")

    if not passed:
        lines += [
            "---",
            "> 🛑 **Commit blocked.** Fix all CRITICAL/HIGH issues before merging this PR.",
            "> Run `git-oops --quality-audit` locally to verify.",
        ]
    else:
        lines += [
            "---",
            "> ⚡ **All quality gates passed.** This PR meets code quality standards.",
        ]

    return "\n".join(lines)


def export_as_json(report: Dict[str, Any]) -> str:
    """Format audit report as compact JSON for machine consumption."""
    return json.dumps(report, indent=2, default=str)


def save_report(report: Dict[str, Any], output_path: str, fmt: str = "markdown") -> str:
    """
    Save the quality audit report to a file.
    fmt: 'markdown' or 'json'
    Returns the written file path.
    """
    if fmt == "json":
        content = export_as_json(report)
        if not output_path.endswith(".json"):
            output_path += ".json"
    else:
        content = export_as_markdown(report)
        if not output_path.endswith(".md"):
            output_path += ".md"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    return output_path
