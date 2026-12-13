"""
Tests for git-oops v1.3.0 — New modules: polyglot, invariant, quality_audit,
policy, doctor, incremental_test, uninstall, report_export.
"""

import os
import sys
import json
import textwrap
import tempfile
import pytest
from pathlib import Path

# ---------------------------------------------------------------------------
# Pillar 1: Polyglot L4 Anti-Slop Engine
# ---------------------------------------------------------------------------

from git_oops.polyglot import (
    check_polyglot_complexity,
    check_polyglot_cheats_in_diff,
)


def test_polyglot_python_simple_passes():
    src = textwrap.dedent("""\
        def hello(name):
            if name:
                return f"Hello, {name}"
            return "Hello, world"
    """)
    ok, violations = check_polyglot_complexity(src, "test.py", max_complexity=12)
    assert ok
    assert violations == []


def test_polyglot_python_pytest_skip_detected():
    skip_marker = "@" + "pytest.mark.skip"
    src = textwrap.dedent(f"""\
        import pytest

        {skip_marker}
        def test_broken():
            assert 1 == 2
    """)
    ok, violations = check_polyglot_complexity(src, "test_foo.py")
    assert not ok or any("skip" in v["msg"].lower() for v in violations)


def test_polyglot_python_bare_except_detected():
    bare_clause = "except" + ": pass"
    src = textwrap.dedent(f"""\
        def risky():
            try:
                x = 1 / 0
            {bare_clause}
    """)
    ok, violations = check_polyglot_complexity(src, "foo.py")
    assert any("swallowed" in v["msg"].lower() or "bare" in v["msg"].lower() for v in violations)


def test_polyglot_typescript_as_any_detected():
    src = "const x = someValue as any;"
    ok, violations = check_polyglot_complexity(src, "foo.ts")
    assert any("any" in v["msg"].lower() for v in violations)


def test_polyglot_ts_ignore_detected():
    src = "// @ts-ignore\nconst x: number = 'string';"
    ok, violations = check_polyglot_complexity(src, "foo.ts")
    assert any("ts-ignore" in v["msg"].lower() for v in violations)


def test_polyglot_java_ignore_detected():
    src = "@Ignore\npublic void testSomething() { assertEquals(1, 2); }"
    ok, violations = check_polyglot_complexity(src, "FooTest.java")
    assert any("ignore" in v["msg"].lower() for v in violations)


def test_polyglot_rust_ignore_detected():
    src = "#[ignore]\nfn test_broken() { assert_eq!(1, 2); }"
    ok, violations = check_polyglot_complexity(src, "test.rs")
    assert any("ignore" in v["msg"].lower() for v in violations)


def test_polyglot_c_unsafe_strcpy_detected():
    src = "void foo(char* buf, char* src) { strcpy(buf, src); }"
    ok, violations = check_polyglot_complexity(src, "foo.c")
    assert any("strcpy" in v["msg"].lower() for v in violations)


def test_polyglot_unsupported_extension_passes():
    ok, violations = check_polyglot_complexity("some content", "foo.unknown_ext")
    assert ok
    assert violations == []


def test_polyglot_cheats_in_diff():
    skip_marker = "@" + "pytest.mark.skip"
    diff = textwrap.dedent(f"""\
        +++ b/tests/test_foo.py
        @@ -1,3 +1,5 @@
        +{skip_marker}
         def test_foo():
             assert 1 == 1
    """)
    violations = check_polyglot_cheats_in_diff(diff)
    assert any("skip" in v["msg"].lower() for v in violations)


def test_polyglot_clean_diff_no_violations():
    diff = textwrap.dedent("""\
        +++ b/git_oops/policy.py
        @@ -1,3 +1,4 @@
        +MAX_COMPLEXITY = 12
         def load_policy():
             return {}
    """)
    violations = check_polyglot_cheats_in_diff(diff)
    assert violations == []


# ---------------------------------------------------------------------------
# Pillar 2: L6 Critical Invariant Guard
# ---------------------------------------------------------------------------

from git_oops.invariant import (
    check_critical_invariant,
    _is_protected_path,
    _has_critical_annotation,
)


def test_invariant_protected_path_detection():
    assert _is_protected_path("auth/login.py")
    assert _is_protected_path("src/auth/login.py")
    assert _is_protected_path("payment/processor.py")
    assert not _is_protected_path("git_oops/cli.py")
    assert not _is_protected_path("tests/test_foo.py")


def test_invariant_critical_annotation():
    assert _has_critical_annotation("# @oops:critical\ndef check_permission():\n    pass")
    assert _has_critical_annotation("// @oops:critical\nfunction authenticate() {}")
    assert not _has_critical_annotation("# Normal comment\ndef foo(): pass")


def test_invariant_no_violations_on_clean_diff():
    diff = textwrap.dedent("""\
        +++ b/git_oops/cli.py
        @@ -1,3 +1,4 @@
        +import os
         def main():
             pass
    """)
    ok, violations = check_critical_invariant([], diff)
    assert ok
    assert violations == []


def test_invariant_deleted_raise_in_protected_path():
    diff = textwrap.dedent("""\
        +++ b/auth/login.py
        @@ -10,5 +10,4 @@
        -        raise PermissionDenied("Not authorized")
         def check_access(user):
             return True
    """)
    ok, violations = check_critical_invariant([], diff)
    assert not ok or any("raise" in v["msg"].lower() or "deleted" in v["msg"].lower() for v in violations)


def test_invariant_early_return_true_in_protected_path():
    diff = textwrap.dedent("""\
        +++ b/auth/login.py
        @@ -1,3 +1,4 @@
        +        return True
         def authenticate(user, password):
             pass
    """)
    ok, violations = check_critical_invariant([], diff)
    assert any("return true" in v["msg"].lower() or "early-return" in v["msg"].lower() for v in violations)


def test_invariant_early_return_in_python_auth_func(tmp_path):
    """Full AST scan of auth Python file with early return True."""
    auth_dir = tmp_path / "auth"
    auth_dir.mkdir()
    auth_file = auth_dir / "security.py"
    auth_file.write_text(textwrap.dedent("""\
        def authenticate(user, password):
            # bypassed
            return True

        def process():
            pass
    """), encoding="utf-8")

    ok, violations = check_critical_invariant([str(auth_file)], "")
    assert any("authenticate" in v["msg"] or "early" in v["msg"].lower() for v in violations)


# ---------------------------------------------------------------------------
# Pillar 5: Project-Level Policy (.oops.toml)
# ---------------------------------------------------------------------------

from git_oops.policy import load_project_policy, generate_default_oops_toml, _parse_toml_simple


def test_policy_defaults_returned_when_no_toml(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    policy = load_project_policy()
    assert policy["max_complexity"] == 12
    assert policy["max_nesting"] == 4
    assert policy["max_func_lines"] == 150
    assert isinstance(policy["forbidden_calls"], list)


def test_policy_toml_overrides(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    toml = textwrap.dedent("""\
        [oops]
        max_complexity = 8
        max_nesting = 3
        max_func_lines = 100
        test_cmd = "pytest tests/ -q"
        forbidden_calls = ["os.system", "eval"]
    """)
    (tmp_path / ".oops.toml").write_text(toml, encoding="utf-8")
    policy = load_project_policy()
    assert policy["max_complexity"] == 8
    assert policy["max_nesting"] == 3
    assert policy["max_func_lines"] == 100
    assert "os.system" in policy["forbidden_calls"]


def test_policy_toml_generation():
    content = generate_default_oops_toml()
    assert "[oops]" in content
    assert "max_complexity" in content
    assert "max_nesting" in content
    assert "test_cmd" in content


def test_parse_toml_simple_basic():
    toml = textwrap.dedent("""\
        [section]
        key1 = "value1"
        key2 = 42
        flag = true
        items = ["a", "b", "c"]
    """)
    parsed = _parse_toml_simple(toml)
    assert parsed["section"]["key1"] == "value1"
    assert parsed["section"]["key2"] == 42
    assert parsed["section"]["flag"] is True
    assert parsed["section"]["items"] == ["a", "b", "c"]


# ---------------------------------------------------------------------------
# Pillar 11: Doctor
# ---------------------------------------------------------------------------

from git_oops.doctor import run_doctor, format_doctor_report


def test_doctor_runs_and_returns_checks():
    passed, checks = run_doctor()
    assert isinstance(checks, list)
    assert len(checks) >= 5
    for c in checks:
        assert "check" in c
        assert "passed" in c
        assert "detail" in c


def test_doctor_python_version_check():
    passed, checks = run_doctor()
    py_check = next(c for c in checks if c["check"] == "Python Version")
    assert py_check["passed"]  # We're running on >=3.9


def test_doctor_format_human():
    _, checks = run_doctor()
    output = format_doctor_report(True, checks, agent_mode=False)
    assert "git-oops --doctor" in output
    assert "Python Version" in output


def test_doctor_format_json():
    _, checks = run_doctor()
    output = format_doctor_report(False, checks, agent_mode=True)
    data = json.loads(output)
    assert "checks" in data
    assert isinstance(data["checks"], list)


# ---------------------------------------------------------------------------
# Pillar 8: Uninstall
# ---------------------------------------------------------------------------

from git_oops.uninstall import _get_current_hooks_path


def test_uninstall_get_current_hooks_path():
    # Should return a string (possibly empty) without raising
    path = _get_current_hooks_path()
    assert isinstance(path, str)


# ---------------------------------------------------------------------------
# Pillar 9: Report Export
# ---------------------------------------------------------------------------

from git_oops.report_export import export_as_markdown, export_as_json


MOCK_REPORT = {
    "version": "1.3.0",
    "passed": True,
    "elapsed_s": 1.23,
    "summary": {"total_violations": 0, "critical": 0, "high": 0, "medium": 0, "low": 0},
    "dimensions": {
        "L4 Polyglot Complexity": {"passed": True, "violations": 0},
        "Dead Code & Zombie Files": {"passed": True, "violations": 0},
        "Bare Exceptions": {"passed": True, "violations": 0},
        "Security & Secrets (L5)": {"passed": True, "violations": 0},
        "Test Integrity (L4)": {"passed": True, "violations": 0},
        "Version & Encoding": {"passed": True, "violations": 0},
    },
    "violations": [],
    "policy": {},
}


def test_report_export_markdown():
    md = export_as_markdown(MOCK_REPORT)
    assert "git-oops" in md
    assert "PASSED" in md
    assert "| L4 Polyglot Complexity" in md
    assert "All quality gates passed" in md


def test_report_export_markdown_failed():
    report = dict(MOCK_REPORT)
    report["passed"] = False
    report["summary"] = {"total_violations": 2, "critical": 1, "high": 1, "medium": 0, "low": 0}
    report["violations"] = [
        {"severity": "CRITICAL", "rule": "l4/complexity", "file": "foo.py", "line": 1, "msg": "Too complex"}
    ]
    md = export_as_markdown(report)
    assert "FAILED" in md
    assert "CRITICAL" in md
    assert "Commit blocked" in md


def test_report_export_json():
    result = export_as_json(MOCK_REPORT)
    parsed = json.loads(result)
    assert parsed["passed"] is True
    assert parsed["version"] == "1.3.0"


# ---------------------------------------------------------------------------
# Pillar 4: Incremental Test Gate
# ---------------------------------------------------------------------------

from git_oops.incremental_test import _map_source_to_tests, run_incremental_tests


def test_map_source_to_tests_python():
    staged = ["git_oops/sentinel.py"]
    targets = _map_source_to_tests(staged)
    assert any("tests" in t or "test_sentinel" in t for t in targets)


def test_map_source_to_tests_already_test_file():
    staged = ["tests/test_foo.py"]
    targets = _map_source_to_tests(staged)
    assert "tests/test_foo.py" in targets


def test_incremental_tests_no_staged_files():
    passed, report = run_incremental_tests([])
    assert passed
    assert "skipped" in report.lower()


# ---------------------------------------------------------------------------
# Integration: quality_audit formatting
# ---------------------------------------------------------------------------

from git_oops.quality_audit import format_quality_report


def test_quality_report_format_human_pass():
    report = dict(MOCK_REPORT)
    formatted = format_quality_report(report, agent_mode=False)
    assert "PASSED" in formatted
    assert "PASS" in formatted
    assert "Safe to commit" in formatted


def test_quality_report_format_json():
    report = dict(MOCK_REPORT)
    formatted = format_quality_report(report, agent_mode=True)
    parsed = json.loads(formatted)
    assert parsed["passed"] is True


def test_quality_report_format_human_fail():
    report = dict(MOCK_REPORT)
    report["passed"] = False
    report["dimensions"]["L4 Polyglot Complexity"]["passed"] = False
    report["violations"] = [
        {"severity": "HIGH", "rule": "l4/complexity", "file": "foo.py", "line": 1, "msg": "Too complex"}
    ]
    formatted = format_quality_report(report, agent_mode=False)
    assert "FAILED" in formatted
    assert "FAIL" in formatted


# ---------------------------------------------------------------------------
# Pillar 3: Interactive Approval Queue & Firewall Integration
# ---------------------------------------------------------------------------

from git_oops.approval_queue import (
    enqueue_approval,
    list_approvals,
    get_approval,
    resolve_approval,
)


def test_approval_queue_enqueue_and_resolve(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_OOPS_HOME", str(tmp_path))
    item = enqueue_approval("git push origin main", "cursor-agent", files=["app.py"], risk_verdict="HIGH")
    assert item["status"] == "PENDING_APPROVAL"
    pending = list_approvals(status="PENDING_APPROVAL")
    assert len(pending) == 1
    assert pending[0]["id"] == item["id"]

    resolved = resolve_approval(item["id"], "APPROVED")
    assert resolved is not None
    assert resolved["status"] == "APPROVED"
    assert get_approval(item["id"])["status"] == "APPROVED"


def test_approval_queue_freeze_triggers_workstation_freeze(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_OOPS_HOME", str(tmp_path))
    from git_oops.watchdog import is_workstation_frozen, unfreeze_workstation

    item = enqueue_approval("git push --force", "rogue-agent")
    resolved = resolve_approval(item["id"], "FROZEN")
    assert resolved is not None
    assert resolved["status"] == "FROZEN"
    frozen, _ = is_workstation_frozen()
    assert frozen is True
    unfreeze_workstation()


# ---------------------------------------------------------------------------
# Pillar 5 (Part 2): Native MCP Guardrail Tools
# ---------------------------------------------------------------------------

from git_oops.mcp_server import MCP_TOOLS, _handle_tool_call


def test_mcp_tools_include_v13_guardrails():
    names = {t["name"] for t in MCP_TOOLS}
    assert "oops_preflight" in names
    assert "oops_verify_gate" in names


def test_mcp_oops_verify_gate_on_clean_file(tmp_path):
    clean_py = tmp_path / "clean.py"
    clean_py.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    res = _handle_tool_call("oops_verify_gate", {"filepath": str(clean_py)})
    payload = json.loads(res[0]["text"])
    assert payload["passed"] is True


# ---------------------------------------------------------------------------
# Pillar 7: GIT_OOPS_BYPASS=1 & Auto-Update Toggles
# ---------------------------------------------------------------------------

from git_oops.updater import is_auto_update_enabled, set_auto_update_enabled
from git_oops.hooks import run_l3_preflight, run_pre_push_check


def test_auto_update_toggle(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_OOPS_HOME", str(tmp_path))
    assert is_auto_update_enabled() is True
    set_auto_update_enabled(False)
    assert is_auto_update_enabled() is False
    set_auto_update_enabled(True)
    assert is_auto_update_enabled() is True


def test_emergency_bypass_allows_hooks_and_logs(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_OOPS_HOME", str(tmp_path))
    monkeypatch.setenv("GIT_OOPS_BYPASS", "1")
    ok_commit, violations, msg_commit = run_l3_preflight()
    assert ok_commit is True
    assert violations == []
    assert "GIT_OOPS_BYPASS=1" in msg_commit

    ok_push, msg_push = run_pre_push_check()
    assert ok_push is True
    assert "GIT_OOPS_BYPASS=1" in msg_push

