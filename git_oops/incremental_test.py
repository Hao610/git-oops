"""
Git-Oops v1.3.0 — Pillar 4: Smart Incremental Test Gate
Maps staged source files to matching test suites and runs them pre-commit.
Blocks commits if targeted tests fail within the timeout.
"""

import os
import re
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional


# ---------------------------------------------------------------------------
# Source → Test file mapping heuristics
# ---------------------------------------------------------------------------

def _map_source_to_tests(staged_files: List[str]) -> List[str]:
    """
    Map staged source files to their likely test counterparts.
    Returns list of test file/directory paths that should be run.
    """
    test_targets = set()

    for fpath in staged_files:
        norm = fpath.replace("\\", "/")
        basename = os.path.splitext(os.path.basename(fpath))[0]

        # Already a test file — include as-is
        if re.search(r'(test_|_test\.|\.test\.|\.spec\.)', norm, re.IGNORECASE):
            test_targets.add(fpath)
            continue

        # Map: src/foo.py → tests/test_foo*.py
        # Map: git_oops/hooks.py → tests/test_oops.py (or test_v1_*.py)
        candidate_patterns = [
            f"tests/test_{basename}.py",
            f"tests/test_{basename}*.py",
            f"tests/*test*{basename}*.py",
            f"test/test_{basename}.py",
            f"test/{basename}_test.py",
            f"__tests__/{basename}.test.ts",
            f"__tests__/{basename}.test.js",
            f"src/__tests__/{basename}.test.ts",
        ]

        for pat in candidate_patterns:
            # Only add if pattern might match (we can't glob here without disk access)
            # We'll add a prefix directory to run pytest on
            if not pat.endswith("*"):
                test_targets.add(pat)
            else:
                # Add the directory
                test_dir = pat.split("/")[0]
                test_targets.add(test_dir)

        # Always add the tests/ directory as a fallback target
        if os.path.exists("tests"):
            test_targets.add("tests")

    return list(test_targets)


def _build_pytest_cmd(test_targets: List[str], timeout: int) -> List[str]:
    """Build the pytest invocation for the given targets."""
    existing = [t for t in test_targets if os.path.exists(t)]
    if not existing:
        # Fall back to running full test suite
        existing = ["tests"]
    return [
        "python", "-m", "pytest",
        *existing,
        "--tb=short",
        "-q",
        f"--timeout={timeout}",
    ]


def run_incremental_tests(
    staged_files: List[str],
    timeout: int = 60,
    test_cmd_override: Optional[str] = None,
) -> Tuple[bool, str]:
    """
    Map staged files to test targets and run them.
    Returns (passed, report_string).
    """
    if not staged_files:
        return True, "No staged files — incremental test gate skipped."

    if test_cmd_override:
        cmd = test_cmd_override.split()
    else:
        test_targets = _map_source_to_tests(staged_files)
        cmd = _build_pytest_cmd(test_targets, timeout)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True, text=True,
            timeout=timeout + 10,
            errors="replace",
        )
        output = (result.stdout + result.stderr).strip()
        if result.returncode == 0:
            # Extract brief summary
            lines = output.splitlines()
            summary = next((l for l in reversed(lines) if "passed" in l or "failed" in l), "Tests completed.")
            return True, f"⚡ Incremental tests PASSED: {summary}"
        else:
            tail = "\n".join(output.splitlines()[-30:])
            return False, f"🛑 Incremental tests FAILED:\n{tail}"

    except subprocess.TimeoutExpired:
        return False, f"🛑 Incremental tests TIMEOUT after {timeout}s — commit blocked."
    except FileNotFoundError:
        # pytest not installed or not in PATH
        return True, "⚠ pytest not found — incremental test gate skipped."
    except Exception as e:
        return False, f"🛑 Incremental test runner error: {e}"


def get_test_violations(staged_files: List[str], policy: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Returns violations list compatible with preflight report format.
    """
    if not policy.get("incremental_tests", True):
        return []

    timeout = policy.get("test_timeout_s", 60)
    test_cmd = policy.get("test_cmd") if policy.get("incremental_tests") else None

    passed, report = run_incremental_tests(staged_files, timeout=timeout, test_cmd_override=test_cmd)
    if passed:
        return []

    return [{
        "rule": "l4/incremental-tests-failed",
        "cwe": "CWE-ANTI-SLOP",
        "severity": "CRITICAL",
        "file": "test suite",
        "line": 1,
        "msg": report,
    }]
