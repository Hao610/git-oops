"""
Git-Oops v1.3.0 — Pillar 8: Symmetric Clean Uninstall (git-oops --uninstall-hooks)
Restores the user's previous core.hooksPath (or unsets it cleanly)
and removes generated hook shims from ~/.git_oops/hooks.
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Tuple


GIT_OOPS_HOME = Path.home() / ".git_oops"
HOOKS_DIR = GIT_OOPS_HOME / "hooks"
MARKER_FILE = GIT_OOPS_HOME / ".hooks_installed"
PREV_HOOKS_BACKUP = GIT_OOPS_HOME / ".previous_hooks_path"


def _get_current_hooks_path() -> str:
    """Get the current global core.hooksPath."""
    try:
        result = subprocess.run(
            ["git", "config", "--global", "--get", "core.hooksPath"],
            capture_output=True, text=True, timeout=5,
        )
        return result.stdout.strip()
    except Exception:
        return ""


def _save_previous_hooks_path(path: str) -> None:
    """Save the previous hooks path before overwriting (called during install)."""
    if path:
        PREV_HOOKS_BACKUP.write_text(path, encoding="utf-8")


def _restore_or_unset_hooks_path() -> Tuple[bool, str]:
    """
    Restore the previous core.hooksPath if it was saved,
    or unset core.hooksPath entirely.
    """
    if PREV_HOOKS_BACKUP.exists():
        prev = PREV_HOOKS_BACKUP.read_text(encoding="utf-8").strip()
        if prev:
            try:
                subprocess.run(
                    ["git", "config", "--global", "core.hooksPath", prev],
                    check=True, capture_output=True,
                )
                return True, f"core.hooksPath restored to previous value: '{prev}'"
            except Exception as e:
                return False, f"Failed to restore core.hooksPath: {e}"

    # No previous path — unset completely
    try:
        subprocess.run(
            ["git", "config", "--global", "--unset", "core.hooksPath"],
            capture_output=True,
        )
        return True, "core.hooksPath unset (no previous value was saved)"
    except Exception as e:
        return False, f"Failed to unset core.hooksPath: {e}"


def uninstall_hooks(remove_state: bool = False) -> Tuple[bool, str]:
    """
    Cleanly uninstall git-oops global hooks:
    1. Verify we own the current core.hooksPath.
    2. Restore previous hooksPath or unset it.
    3. Remove generated hook shims.
    4. Optionally remove ~/.git_oops state directory.

    Returns (success, message).
    """
    current_path = _get_current_hooks_path()
    expected = str(HOOKS_DIR).replace("\\", "/")

    if current_path and current_path != expected:
        return False, (
            f"core.hooksPath is '{current_path}' (not managed by git-oops). "
            "Uninstall aborted to avoid breaking your existing hook setup."
        )

    ok, msg = _restore_or_unset_hooks_path()
    if not ok:
        return False, msg

    # Remove generated hook shims
    removed_files = []
    for hook_name in ("pre-commit", "pre-push", "pre-commit.bat", "pre-push.bat"):
        hook_path = HOOKS_DIR / hook_name
        if hook_path.exists():
            try:
                hook_path.unlink()
                removed_files.append(str(hook_path))
            except Exception:
                pass

    # Remove marker
    if MARKER_FILE.exists():
        MARKER_FILE.unlink()
    if PREV_HOOKS_BACKUP.exists():
        PREV_HOOKS_BACKUP.unlink()

    # Optionally remove all state
    if remove_state and GIT_OOPS_HOME.exists():
        try:
            shutil.rmtree(GIT_OOPS_HOME)
            return True, f"git-oops fully uninstalled. All state removed from {GIT_OOPS_HOME}."
        except Exception as e:
            return False, f"Partial uninstall: hooks removed but state cleanup failed: {e}"

    removed_summary = f"{len(removed_files)} hook shim(s) removed"
    return True, (
        f"git-oops hooks uninstalled successfully. {removed_summary}. "
        f"{msg}. Run 'git-oops --install-hooks' to reinstall."
    )
