"""
Git-Oops v1.3.1 — Pillar 2: L6 Critical Invariant Guard
Prevents AI agents from silently weakening security-critical code paths.
Monitors auth/, payment/, crypto/, permission/ directories and @oops:critical annotations.
"""

import re
import ast
from typing import List, Dict, Any, Tuple, Optional

# ---------------------------------------------------------------------------
# Protected path prefixes and annotations
# ---------------------------------------------------------------------------

PROTECTED_PATH_PREFIXES = (
    "auth/", "authentication/", "payment/", "payments/",
    "crypto/", "cryptography/", "permission/", "permissions/",
    "security/", "login/", "oauth/", "token/", "rbac/",
)

CRITICAL_ANNOTATION = re.compile(r"#\s*@oops:critical|//\s*@oops:critical", re.IGNORECASE)

# ---------------------------------------------------------------------------
# Python-specific bypass detection patterns
# ---------------------------------------------------------------------------

_EARLY_RETURN_TRUE = re.compile(
    r"^\s*return\s+True\b",
    re.MULTILINE,
)
_DELETED_RAISE = re.compile(r"^\s*raise\s+", re.MULTILINE)
_RELAXED_PERMISSION = re.compile(
    r"(?:if\s+.*?(?:is_admin|has_permission|is_authenticated|is_authorized|check_access|verify|allowed).*?:\s*pass"
    r"|if\s+not\s+.*?(?:is_admin|has_permission|is_authenticated).*?:\s*return\s+True)",
    re.IGNORECASE | re.DOTALL,
)

# Patterns that suggest a security function was simplified to always pass
_AUTH_FUNC_NAMES = re.compile(
    r"def\s+(authenticate|authorize|check_permission|verify_token|is_authenticated|"
    r"has_permission|validate_token|check_access|login|is_admin|require_permission)\s*\(",
    re.IGNORECASE,
)


def _is_protected_path(filepath: str) -> bool:
    """Returns True if file is in a protected security-critical directory."""
    norm = filepath.replace("\\", "/").lower()
    return any(norm.startswith(prefix) or f"/{prefix}" in norm for prefix in PROTECTED_PATH_PREFIXES)


def _has_critical_annotation(source: str) -> bool:
    """Returns True if file contains @oops:critical annotation."""
    return bool(CRITICAL_ANNOTATION.search(source))


def _extract_function_body(source: str, func_name: str) -> Optional[str]:
    """Extract function body for a named function from Python source."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func_name:
            lines = source.splitlines()
            start = node.lineno - 1
            end = getattr(node, "end_lineno", node.lineno)
            return "\n".join(lines[start:end])
    return None


def _check_python_bypass(filepath: str, source: str) -> List[Dict[str, Any]]:
    """Detect Python-specific invariant bypass patterns in auth/security functions."""
    violations: List[Dict[str, Any]] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return violations

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        name = node.name.lower()
        is_auth_func = any(kw in name for kw in (
            "auth", "login", "permission", "verify", "token", "access",
            "admin", "credential", "check", "validate",
        ))
        if not is_auth_func:
            continue

        # Check for early return True (classic bypass)
        for child in ast.walk(node):
            if isinstance(child, ast.Return):
                if isinstance(child.value, ast.Constant) and child.value.value is True:
                    violations.append({
                        "rule": "l6/invariant-early-return-true",
                        "cwe": "CWE-285",
                        "severity": "CRITICAL",
                        "file": filepath,
                        "line": child.lineno,
                        "msg": (
                            f"[L6 CRITICAL INVARIANT] Function '{node.name}' contains "
                            f"early 'return True' — potential auth bypass at line {child.lineno}. "
                            "L8 Human Affirmation required before commit."
                        ),
                    })

    return violations


def _append_file_violations(
    violations: List[Dict[str, Any]],
    target_file: str,
    removed_raises: int,
    added_returns: int
) -> None:
    """Helper to append accumulated bypass findings for a file."""
    if removed_raises > 0:
        violations.append({
            "rule": "l6/invariant-deleted-raise",
            "cwe": "CWE-754",
            "severity": "CRITICAL",
            "file": target_file,
            "line": 1,
            "msg": (
                f"[L6 CRITICAL INVARIANT] {removed_raises} security raise/throw statement(s) "
                f"deleted from protected file '{target_file}'. L8 Human Affirmation required."
            ),
        })
    if added_returns > 0:
        violations.append({
            "rule": "l6/invariant-early-return-bypass",
            "cwe": "CWE-285",
            "severity": "CRITICAL",
            "file": target_file,
            "line": 1,
            "msg": (
                f"[L6 CRITICAL INVARIANT] {added_returns} new early-return shortcut(s) "
                f"added to protected file '{target_file}'. L8 Human Affirmation required."
            ),
        })


def _check_diff_bypass(diff_text: str) -> List[Dict[str, Any]]:
    """Scan a git diff for deleted security checks or added returns in protected paths."""
    violations: List[Dict[str, Any]] = []
    current_file = ""
    is_protected = False
    removed_raises = 0
    added_early_returns = 0

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            if is_protected:
                _append_file_violations(violations, current_file, removed_raises, added_early_returns)
            current_file = line[6:].strip()
            is_protected = _is_protected_path(current_file)
            removed_raises = 0
            added_early_returns = 0
            continue

        if not is_protected:
            continue

        if line.startswith("-") and not line.startswith("---"):
            if re.search(r"\braise\b|\bthrow\b", line[1:]):
                removed_raises += 1
        elif line.startswith("+") and not line.startswith("+++"):
            if re.search(r"\breturn\s+True\b|\breturn\s+true\b", line[1:]):
                added_early_returns += 1

    if is_protected:
        _append_file_violations(violations, current_file, removed_raises, added_early_returns)

    return violations


def check_critical_invariant(
    staged_files: List[str],
    diff_text: str,
) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    L6 Critical Invariant Guard full check:
    1. Scan diff for deleted raises and bypass patterns in protected paths.
    2. Full AST analysis on staged Python files in protected paths.
    """
    import os
    violations: List[Dict[str, Any]] = []
    violations.extend(_check_diff_bypass(diff_text))

    for fpath in staged_files:
        if not fpath.endswith(".py") or not os.path.exists(fpath):
            continue
        norm = fpath.replace("\\", "/")
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                src = f.read()
        except Exception:
            continue

        if _is_protected_path(norm) or _has_critical_annotation(src):
            violations.extend(_check_python_bypass(fpath, src))

    passed = not any(v.get("severity") == "CRITICAL" for v in violations)
    return passed, violations
