"""
Global Pytest Configuration and Test Isolation Fixtures for Git-Oops.
Guarantees absolute sandbox isolation so test executions never pollute
the host operator's production memory, audit logs, or circuit breaker telemetry.
"""

import os
from pathlib import Path
import pytest

# Test modules are imported during collection, before fixtures run.  Set a
# writable home up front so module-level paths remain isolated as well.
_TEST_HOME = Path(__file__).parent.parent / ".pytest-state"
os.environ.setdefault("GIT_OOPS_HOME", str(_TEST_HOME))


@pytest.fixture(autouse=True)
def isolate_git_oops_memory(tmp_path, monkeypatch):
    """Isolates blackbox flight recorder, freeze locks, scope, and velocity into an ephemeral temp sandbox."""
    test_mem = str(tmp_path / "sandbox_memory")
    test_home = str(tmp_path / "sandbox_home")
    os.makedirs(test_mem, exist_ok=True)
    os.makedirs(test_home, exist_ok=True)
    monkeypatch.setenv("GIT_OOPS_MEMORY_DIR", test_mem)
    monkeypatch.setenv("GIT_OOPS_HOME", test_home)
    yield test_mem
