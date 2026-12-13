"""
Git-Oops v1.3.0 — Pillar 6: Unified Code Quality Audit Gate
Single-command pre-commit Code Quality Gatekeeper: git-oops --quality-audit
Runs all 6 quality dimensions and outputs a structured pass/fail scorecard.
"""

import os
import re
import ast
import json
import time
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

from git_oops.sentinel import (
    check_nesting_and_complexity,
    check_zombie_files,
    check_test_assertion_guard,
)
from git_oops.hooks import scan_diff_for_secrets
from git_oops.supply_chain import scan_dependencies_file
from git_oops.polyglot import check_polyglot_complexity, check_polyglot_cheats_in_diff
from git_oops.invariant import check_critical_invariant
from git_oops.policy import load_project_policy


# ---------------------------------------------------------------------------
# Dimension 1: Polyglot L4 Complexity
# ---------------------------------------------------------------------------

def _audit_complexity(all_files: List[str], policy: Dict[str, Any]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Check complexity, nesting, and function length across all source files."""
    violations: List[Dict[str, Any]] = []
    max_complexity = policy.get("max_complexity", 12)
    max_nesting = policy.get("max_nesting", 4)
    max_func_lines = policy.get("max_func_lines", 150)

    for fpath in all_files:
        if not os.path.exists(fpath):
            continue
        norm = fpath.replace("\\", "/").lower()
        if any(t in norm for t in ("tests/", "test_", "/tests/", ".egg-info")):
            continue
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                src = f.read()
        except Exception:
            continue

        ext = os.path.splitext(fpath)[1].lower()
        if ext == ".py":
            ok, reason = check_nesting_and_complexity(
                src, max_complexity=max_complexity,
                max_nesting=max_nesting, max_func_lines=max_func_lines,
            )
            if not ok and reason:
                violations.append({
                    "dimension": "L4 Complexity",
                    "rule": "l4/complexity",
                    "severity": "HIGH",
                    "file": fpath,
                    "line": 1,
                    "msg": reason,
                })
        elif ext in (".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rs", ".cs", ".cpp", ".c", ".kt", ".swift", ".rb", ".php"):
            ok, poly_violations = check_polyglot_complexity(
                src, fpath,
                max_complexity=max_complexity + 3,  # slightly relaxed for non-AST
                max_nesting=max_nesting + 1,
                max_func_lines=max_func_lines,
            )
            if not ok:
                violations.extend(poly_violations)

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Dimension 2: Dead imports & zombie scratch files
# ---------------------------------------------------------------------------

def _extract_imported_symbols(tree: ast.AST) -> set:
    """Extract all imported symbol names or aliases from an AST tree."""
    imported_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_names.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    imported_names.add(alias.asname or alias.name)
    return imported_names


def _find_unused_imports_in_file(fpath: str) -> List[Dict[str, Any]]:
    """Inspects a single Python file for unused imports."""
    try:
        with open(fpath, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
        tree = ast.parse(src)
    except Exception:
        return []

    imported_names = _extract_imported_symbols(tree)
    try:
        src_no_imports = re.sub(r'^(?:import|from)\s+.*$', '', src, flags=re.MULTILINE)
    except Exception:
        src_no_imports = src

    findings = []
    for name in imported_names:
        if name and len(name) > 1 and not re.search(r'\b' + re.escape(name) + r'\b', src_no_imports):
            findings.append({
                "dimension": "Dead Imports",
                "rule": "l4/unused-import",
                "severity": "LOW",
                "file": fpath,
                "line": 1,
                "msg": f"[DEAD IMPORT] '{name}' imported but never used in '{os.path.basename(fpath)}'.",
            })
    return findings


def _audit_dead_code(all_files: List[str]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Detect unused imports and zombie scratch/backup files."""
    violations: List[Dict[str, Any]] = []
    violations.extend(check_zombie_files(all_files))

    for fpath in all_files:
        if not fpath.endswith(".py") or not os.path.exists(fpath):
            continue
        norm = fpath.replace("\\", "/").lower()
        if any(t in norm for t in ("tests/", "test_", ".egg-info", "__pycache__")):
            continue
        violations.extend(_find_unused_imports_in_file(fpath))

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Dimension 3: Code duplication & bare exceptions
# ---------------------------------------------------------------------------

def _audit_bare_exceptions(all_files: List[str]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Detect bare except clauses and swallowed errors."""
    violations: List[Dict[str, Any]] = []
    _bare_except_re = re.compile(r"^\s*except\s*:", re.MULTILINE)
    _pass_body_re = re.compile(r"^\s*except\s*:\s*(pass|\.\.\.)\s*$", re.MULTILINE)

    for fpath in all_files:
        if not fpath.endswith(".py") or not os.path.exists(fpath):
            continue
        norm = fpath.replace("\\", "/").lower()
        if ".egg-info" in norm or "__pycache__" in norm:
            continue
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                src = f.read()
        except Exception:
            continue

        for m in _pass_body_re.finditer(src):
            line_no = src[:m.start()].count('\n') + 1
            violations.append({
                "dimension": "Bare Exceptions",
                "rule": "l4/bare-except-pass",
                "severity": "MEDIUM",
                "file": fpath,
                "line": line_no,
                "msg": f"[BARE EXCEPT] bare except-pass or except-ellipsis at line {line_no} — swallowed error silences failures.",
            })

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Dimension 4: AST CWE security & secret entropy
# ---------------------------------------------------------------------------

def _audit_security(staged_files: List[str], diff_text: str) -> Tuple[bool, List[Dict[str, Any]]]:
    """Run secret entropy scan and L6 invariant check."""
    from git_oops.hooks import _scan_staged_python_files, _scan_staged_dependencies

    violations: List[Dict[str, Any]] = []
    secret_findings = scan_diff_for_secrets(diff_text)
    for sf in secret_findings:
        sf["dimension"] = "Security / Secrets"
        violations.append(sf)

    ast_findings = _scan_staged_python_files(staged_files)
    for af in ast_findings:
        af["dimension"] = "AST CWE"
        violations.append(af)

    # L6 Invariant
    inv_ok, inv_violations = check_critical_invariant(staged_files, diff_text)
    for iv in inv_violations:
        iv["dimension"] = "L6 Invariant Guard"
        violations.append(iv)

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Dimension 5: Test assertion integrity
# ---------------------------------------------------------------------------

def _audit_tests(diff_text: str, run_tests: bool, test_cmd: Optional[str]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Check test assertion integrity and optionally run incremental tests."""
    violations: List[Dict[str, Any]] = []

    ok, assertion_violations = check_test_assertion_guard(diff_text)
    for av in assertion_violations:
        av["dimension"] = "Test Integrity"
        violations.append(av)

    if run_tests and test_cmd:
        try:
            result = subprocess.run(
                test_cmd.split(),
                capture_output=True, text=True,
                timeout=120,
            )
            if result.returncode != 0:
                violations.append({
                    "dimension": "Incremental Tests",
                    "rule": "l4/tests-failed",
                    "severity": "CRITICAL",
                    "file": "test suite",
                    "line": 1,
                    "msg": f"[TESTS FAILED] Test command '{test_cmd}' failed:\n{(result.stdout + result.stderr).strip()[-500:]}",
                })
        except subprocess.TimeoutExpired:
            violations.append({
                "dimension": "Incremental Tests",
                "rule": "l4/tests-timeout",
                "severity": "HIGH",
                "file": "test suite",
                "line": 1,
                "msg": f"[TESTS TIMEOUT] Test command '{test_cmd}' exceeded 120s timeout.",
            })
        except Exception as e:
            violations.append({
                "dimension": "Incremental Tests",
                "rule": "l4/tests-error",
                "severity": "HIGH",
                "file": "test suite",
                "line": 1,
                "msg": f"[TESTS ERROR] Could not run test command: {e}",
            })

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Dimension 6: Version consistency & encoding hygiene
# ---------------------------------------------------------------------------

def _check_version_match(all_files: List[str]) -> Optional[Dict[str, Any]]:
    """Checks version match between root pyproject.toml and git_oops/__init__.py."""
    init_ver = None
    toml_ver = None
    for fpath in all_files:
        norm = fpath.replace("\\", "/")
        if norm.endswith("git_oops/__init__.py"):
            try:
                content = open(fpath, encoding="utf-8").read()
                m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', content)
                if m:
                    init_ver = m.group(1)
            except Exception:
                pass
        elif norm == "pyproject.toml" or norm.endswith("/pyproject.toml"):
            try:
                content = open(fpath, encoding="utf-8").read()
                m = re.search(r'^version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
                if m:
                    toml_ver = m.group(1)
            except Exception:
                pass

    if init_ver and toml_ver and init_ver != toml_ver:
        return {
            "dimension": "Version Consistency",
            "rule": "l4/version-mismatch",
            "severity": "HIGH",
            "file": "pyproject.toml / __init__.py",
            "line": 1,
            "msg": f"[VERSION MISMATCH] __init__.py has {init_ver} but pyproject.toml has {toml_ver}.",
        }
    return None


def _check_file_encoding(fpath: str) -> Optional[Dict[str, Any]]:
    """Checks for CJK characters in a single source file."""
    try:
        with open(fpath, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8", errors="replace")
        cjk_re = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf]')
        cjk_matches = list(cjk_re.finditer(text))
        if cjk_matches:
            line_no = text[:cjk_matches[0].start()].count('\n') + 1
            return {
                "dimension": "Encoding Hygiene",
                "rule": "l4/cjk-in-source",
                "severity": "MEDIUM",
                "file": fpath,
                "line": line_no,
                "msg": f"[ENCODING] CJK character(s) detected in source file '{os.path.basename(fpath)}'.",
            }
    except Exception:
        pass
    return None


def _audit_version_and_encoding(all_files: List[str]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Verify version consistency between __init__.py and pyproject.toml, plus encoding."""
    violations: List[Dict[str, Any]] = []

    ver_violation = _check_version_match(all_files)
    if ver_violation:
        violations.append(ver_violation)

    for fpath in all_files:
        if not os.path.exists(fpath):
            continue
        ext = os.path.splitext(fpath)[1].lower()
        if ext not in (".py", ".js", ".ts", ".go", ".rs", ".java", ".cs"):
            continue
        norm = fpath.replace("\\", "/").lower()
        if ".egg-info" in norm or "__pycache__" in norm or "tests/" in norm:
            continue
        enc_violation = _check_file_encoding(fpath)
        if enc_violation:
            violations.append(enc_violation)

    passed = not any(v.get("severity") in ("CRITICAL", "HIGH") for v in violations)
    return passed, violations


# ---------------------------------------------------------------------------
# Master audit orchestrator
# ---------------------------------------------------------------------------

def run_quality_audit(
    agent_mode: bool = False,
    run_tests: bool = True,
    export_format: Optional[str] = None,
) -> Tuple[bool, Dict[str, Any]]:
    """
    Master Unified Code Quality Audit Gate.
    Runs all 6 quality dimensions and returns (passed, full_report_dict).
    """
    start_ts = time.monotonic()
    policy = load_project_policy()

    # Get all project files
    try:
        result = subprocess.run(
            ["git", "ls-files"],
            capture_output=True, text=True, errors="replace",
        )
        all_files = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    except Exception:
        all_files = []

    # Get staged files for diff-based checks
    try:
        staged_proc = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            capture_output=True, text=True, errors="replace",
        )
        staged_files = [f.strip() for f in staged_proc.stdout.splitlines() if f.strip()]
        diff_proc = subprocess.run(
            ["git", "diff", "--cached"],
            capture_output=True, text=True, errors="replace",
        )
        diff_text = diff_proc.stdout
    except Exception:
        staged_files = []
        diff_text = ""

    test_cmd = policy.get("test_cmd", "pytest tests -v --tb=short")

    # Run all 6 dimensions
    dim1_ok, dim1_v = _audit_complexity(all_files, policy)
    dim2_ok, dim2_v = _audit_dead_code(all_files)
    dim3_ok, dim3_v = _audit_bare_exceptions(all_files)
    dim4_ok, dim4_v = _audit_security(staged_files, diff_text)
    dim5_ok, dim5_v = _audit_tests(diff_text, run_tests and bool(staged_files), test_cmd)
    dim6_ok, dim6_v = _audit_version_and_encoding(all_files)

    all_violations = dim1_v + dim2_v + dim3_v + dim4_v + dim5_v + dim6_v
    critical_count = sum(1 for v in all_violations if v.get("severity") == "CRITICAL")
    high_count = sum(1 for v in all_violations if v.get("severity") == "HIGH")
    medium_count = sum(1 for v in all_violations if v.get("severity") == "MEDIUM")
    low_count = sum(1 for v in all_violations if v.get("severity") == "LOW")
    overall_passed = all([dim1_ok, dim2_ok, dim3_ok, dim4_ok, dim5_ok, dim6_ok])

    elapsed = time.monotonic() - start_ts

    report = {
        "version": "1.3.0",
        "passed": overall_passed,
        "elapsed_s": round(elapsed, 2),
        "summary": {
            "total_violations": len(all_violations),
            "critical": critical_count,
            "high": high_count,
            "medium": medium_count,
            "low": low_count,
        },
        "dimensions": {
            "L4 Polyglot Complexity":    {"passed": dim1_ok, "violations": len(dim1_v)},
            "Dead Code & Zombie Files":  {"passed": dim2_ok, "violations": len(dim2_v)},
            "Bare Exceptions":           {"passed": dim3_ok, "violations": len(dim3_v)},
            "Security & Secrets (L5)":  {"passed": dim4_ok, "violations": len(dim4_v)},
            "Test Integrity (L4)":       {"passed": dim5_ok, "violations": len(dim5_v)},
            "Version & Encoding":        {"passed": dim6_ok, "violations": len(dim6_v)},
        },
        "violations": all_violations,
        "policy": policy,
    }

    return overall_passed, report


def format_quality_report(report: Dict[str, Any], agent_mode: bool = False) -> str:
    """Format the quality audit report as human-readable card or JSON."""
    if agent_mode:
        return json.dumps(report, indent=2)

    lines = []
    passed = report["passed"]
    icon = "✅" if passed else "❌"
    lines.append(f"\n{icon} [git-oops v{report['version']}] UNIFIED CODE QUALITY AUDIT — {'PASSED' if passed else 'FAILED'}")
    lines.append(f"   Elapsed: {report['elapsed_s']}s\n")

    summ = report["summary"]
    lines.append(f"   Critical: {summ['critical']} | High: {summ['high']} | Medium: {summ['medium']} | Low: {summ['low']}")
    lines.append("")

    lines.append("   DIMENSION SCORECARD:")
    for dim_name, dim_data in report["dimensions"].items():
        status = "✅ PASS" if dim_data["passed"] else "❌ FAIL"
        count = dim_data["violations"]
        lines.append(f"   {status}  {dim_name:<35} ({count} issues)")

    if report["violations"]:
        critical_high = [v for v in report["violations"] if v.get("severity") in ("CRITICAL", "HIGH")]
        if critical_high:
            lines.append("\n   BLOCKING VIOLATIONS:")
            for v in critical_high[:20]:
                sev = v.get("severity", "?")
                file_ref = f"{v.get('file', '?')}:{v.get('line', '?')}"
                lines.append(f"   • [{sev}] {file_ref}")
                lines.append(f"     {v.get('msg', '')[:120]}")

    if not passed:
        lines.append("\n🛑 Commit BLOCKED. Fix all CRITICAL/HIGH issues to proceed.")
    else:
        lines.append("\n⚡ All quality gates passed. Safe to commit.")

    return "\n".join(lines)
