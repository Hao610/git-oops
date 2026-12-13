"""
Git-Oops v1.3.0 — Pillar 5: Project-Level Policy (.oops.toml)
Loads per-repository team governance thresholds from .oops.toml.
Falls back to sensible defaults if not present.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


_DEFAULT_POLICY: Dict[str, Any] = {
    "max_complexity": 12,
    "max_nesting": 4,
    "max_func_lines": 150,
    "forbidden_calls": [],
    "protected_paths": [],
    "test_cmd": "pytest tests -v --tb=short",
    "secret_patterns": [],
    "quality_audit_on_commit": True,
    "incremental_tests": True,
    "export_report": False,
}


def _find_repo_root() -> Optional[Path]:
    """Walk up from CWD to find the git repo root."""
    cwd = Path.cwd()
    for parent in [cwd] + list(cwd.parents):
        if (parent / ".git").exists():
            return parent
    return None


def _parse_toml_value(raw_val: str) -> Any:
    """Parses a single scalar or list value from a TOML assignment."""
    if raw_val.lower() in ("true", "false"):
        return raw_val.lower() == "true"
    try:
        return int(raw_val)
    except ValueError:
        pass
    if (raw_val.startswith('"') and raw_val.endswith('"')) or (raw_val.startswith("'") and raw_val.endswith("'")):
        return raw_val[1:-1]
    if raw_val.startswith("[") and raw_val.endswith("]"):
        inner = raw_val[1:-1]
        return re.findall(r'["\']([^"\']*)["\']', inner)
    return raw_val


def _resolve_toml_section(root: Dict[str, Any], section_name: str) -> Dict[str, Any]:
    """Resolves or creates nested section dicts from a section header string."""
    keys = section_name.strip().split(".")
    target = root
    for k in keys:
        target = target.setdefault(k, {})
    return target


def _parse_toml_simple(text: str) -> Dict[str, Any]:
    """
    Minimal TOML parser for flat key=value and [section] tables.
    Handles: strings, integers, booleans, inline string arrays.
    """
    result: Dict[str, Any] = {}
    section = result

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("[") and line.endswith("]") and not line.startswith("[["):
            section = _resolve_toml_section(result, line[1:-1])
            continue

        if "=" not in line:
            continue

        key, _, raw_val = line.partition("=")
        section[key.strip()] = _parse_toml_value(raw_val.strip())

    return result


def load_project_policy() -> Dict[str, Any]:
    """
    Load .oops.toml from the repo root (or CWD).
    Merges with defaults; unknown keys are preserved for extensibility.
    """
    policy = dict(_DEFAULT_POLICY)

    repo_root = _find_repo_root()
    search_paths = []
    if repo_root:
        search_paths.append(repo_root / ".oops.toml")
    search_paths.append(Path.cwd() / ".oops.toml")

    for toml_path in search_paths:
        if toml_path.exists():
            try:
                raw = toml_path.read_text(encoding="utf-8")
                parsed = _parse_toml_simple(raw)
                oops_section = parsed.get("oops", parsed)
                for k, v in oops_section.items():
                    policy[k] = v
                if isinstance(parsed.get("forbidden_calls"), list):
                    policy["forbidden_calls"] = parsed["forbidden_calls"]
                if isinstance(parsed.get("protected_paths"), list):
                    policy["protected_paths"] = parsed["protected_paths"]
            except Exception:
                pass
            break

    return policy


def generate_default_oops_toml() -> str:
    """Generate a default .oops.toml template for new repositories."""
    return """\
# .oops.toml — git-oops v1.3.0 Project-Level Policy
# Place this file at the repository root.

[oops]
# McCabe cyclomatic complexity limit per function
max_complexity = 12

# Maximum nesting depth per function
max_nesting = 4

# Maximum function length in lines
max_func_lines = 150

# Test command to run for incremental test gate
test_cmd = "pytest tests -v --tb=short"

# Run quality audit automatically before every commit
quality_audit_on_commit = true

# Run incremental tests before commit
incremental_tests = true

# Custom forbidden API calls (team policy violations)
forbidden_calls = []

# Additional protected path prefixes (beyond defaults)
protected_paths = []

# Custom secret regex patterns (e.g. new AI provider keys)
secret_patterns = []

# Export PR compliance report on quality-audit
export_report = false
"""
