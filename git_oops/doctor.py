"""
Git-Oops v1.3.0 — Pillar 11: One-Command Diagnostics (git-oops --doctor)
Single-command health check for Python/Git versions, hooks binding,
permissions, local LLM connectivity, and rule integrity.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple


GIT_OOPS_HOME = Path.home() / ".git_oops"
HOOKS_DIR = GIT_OOPS_HOME / "hooks"
MARKER_FILE = GIT_OOPS_HOME / ".hooks_installed"


def _check_python_version() -> Dict[str, Any]:
    """Verify Python version meets minimum requirements."""
    version = sys.version_info
    ok = version >= (3, 9)
    return {
        "check": "Python Version",
        "passed": ok,
        "detail": f"Python {version.major}.{version.minor}.{version.micro} ({'OK' if ok else 'REQUIRES >= 3.9'})",
    }


def _check_git_version() -> Dict[str, Any]:
    """Verify Git is installed and usable."""
    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True, text=True, timeout=5,
        )
        ok = result.returncode == 0
        return {
            "check": "Git Installation",
            "passed": ok,
            "detail": result.stdout.strip() if ok else "Git not found in PATH",
        }
    except Exception as e:
        return {"check": "Git Installation", "passed": False, "detail": str(e)}


def _check_hooks_binding() -> Dict[str, Any]:
    """Verify core.hooksPath is bound to git-oops hooks directory."""
    try:
        result = subprocess.run(
            ["git", "config", "--global", "--get", "core.hooksPath"],
            capture_output=True, text=True, timeout=5,
        )
        hooks_path = result.stdout.strip()
        expected = str(HOOKS_DIR).replace("\\", "/")
        ok = hooks_path == expected
        pre_commit = (HOOKS_DIR / "pre-commit").exists()
        pre_push = (HOOKS_DIR / "pre-push").exists()
        detail = (
            f"core.hooksPath = '{hooks_path}' | "
            f"pre-commit: {'✓' if pre_commit else '✗'} | "
            f"pre-push: {'✓' if pre_push else '✗'}"
        )
        return {"check": "Hooks Binding", "passed": ok and pre_commit and pre_push, "detail": detail}
    except Exception as e:
        return {"check": "Hooks Binding", "passed": False, "detail": str(e)}


def _check_state_dir_permissions() -> Dict[str, Any]:
    """Verify ~/.git_oops/ is writable."""
    try:
        GIT_OOPS_HOME.mkdir(parents=True, exist_ok=True)
        test_file = GIT_OOPS_HOME / ".doctor_write_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink()
        return {
            "check": "State Directory Permissions",
            "passed": True,
            "detail": f"{GIT_OOPS_HOME} is writable",
        }
    except Exception as e:
        return {
            "check": "State Directory Permissions",
            "passed": False,
            "detail": f"{GIT_OOPS_HOME} is NOT writable: {e}",
        }


def _check_rules_integrity() -> Dict[str, Any]:
    """Verify security rules file exists and is valid JSON."""
    try:
        from git_oops.rules import load_security_rules, RULES_FILE
        rules = load_security_rules()
        rule_count = len(rules.get("secret_patterns", [])) + len(rules.get("malicious_packages", []))
        return {
            "check": "Security Rules Integrity",
            "passed": True,
            "detail": f"Rules file valid — {rule_count} active rule entries loaded from {RULES_FILE}",
        }
    except Exception as e:
        return {
            "check": "Security Rules Integrity",
            "passed": False,
            "detail": f"Rules load failed: {e}",
        }


def _check_local_llm() -> Dict[str, Any]:
    """Check if local LLM (Ollama) is accessible."""
    try:
        import urllib.request
        req = urllib.request.Request(
            "http://localhost:11434/api/tags",
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            data = json.loads(resp.read().decode())
            models = [m.get("name", "?") for m in data.get("models", [])]
            return {
                "check": "Local LLM (Ollama)",
                "passed": True,
                "detail": f"Ollama running — models: {', '.join(models[:3]) or 'none'}",
            }
    except Exception:
        return {
            "check": "Local LLM (Ollama)",
            "passed": False,
            "detail": "Ollama not running or not installed (optional — cloud LLMs still work)",
        }


def _check_version_consistency() -> Dict[str, Any]:
    """Verify __init__.py and pyproject.toml versions match."""
    import re
    init_ver = None
    toml_ver = None
    try:
        init_path = Path(__file__).parent / "__init__.py"
        content = init_path.read_text(encoding="utf-8")
        m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', content)
        init_ver = m.group(1) if m else "?"
    except Exception:
        init_ver = "unreadable"

    try:
        toml_path = Path(__file__).parent.parent / "pyproject.toml"
        content = toml_path.read_text(encoding="utf-8")
        m = re.search(r'^version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
        toml_ver = m.group(1) if m else "?"
    except Exception:
        toml_ver = "unreadable"

    ok = init_ver == toml_ver
    return {
        "check": "Version Consistency",
        "passed": ok,
        "detail": f"__init__.py={init_ver} | pyproject.toml={toml_ver}",
    }


def run_doctor(agent_mode: bool = False) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    Run all health checks and return (overall_passed, checks_list).
    Each check: {'check': str, 'passed': bool, 'detail': str}
    """
    checks = [
        _check_python_version(),
        _check_git_version(),
        _check_hooks_binding(),
        _check_state_dir_permissions(),
        _check_rules_integrity(),
        _check_version_consistency(),
        _check_local_llm(),
    ]
    overall = all(c["passed"] for c in checks if c["check"] != "Local LLM (Ollama)")
    return overall, checks


def format_doctor_report(passed: bool, checks: List[Dict[str, Any]], agent_mode: bool = False) -> str:
    """Format doctor report as human card or JSON."""
    if agent_mode:
        return json.dumps({"passed": passed, "checks": checks}, indent=2)

    lines = []
    icon = "✅" if passed else "⚠️"
    lines.append(f"\n{icon} [git-oops --doctor] System Health Check\n")
    for c in checks:
        status = "✅" if c["passed"] else "❌"
        lines.append(f"  {status}  {c['check']:<40} {c['detail']}")
    lines.append("")
    if passed:
        lines.append("  All critical systems nominal. git-oops is fully operational.")
    else:
        lines.append("  Some checks failed. Run 'git-oops --install-hooks' to repair hook binding.")
    return "\n".join(lines)
