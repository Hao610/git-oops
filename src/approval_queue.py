"""
Git-Oops v1.3.0 — Pillar 3: Interactive Approval Queue for Web HUD
Manages PENDING_APPROVAL requests when an AI agent triggers a gated action
without a physical TTY, allowing one-click Approve / Reject / Freeze via HUD.
"""

import os
import json
import time
import uuid
import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _get_queue_file() -> Path:
    home = os.environ.get("GIT_OOPS_HOME", str(Path.home() / ".git_oops"))
    return Path(home) / "approvals.json"


def _load_queue() -> List[Dict[str, Any]]:
    qfile = _get_queue_file()
    if not qfile.exists():
        return []
    try:
        data = json.loads(qfile.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_queue(items: List[Dict[str, Any]]) -> None:
    qfile = _get_queue_file()
    qfile.parent.mkdir(parents=True, exist_ok=True)
    qfile.write_text(json.dumps(items[-50:], indent=2), encoding="utf-8")


def enqueue_approval(
    command: str,
    agent_id: str,
    files: Optional[List[str]] = None,
    risk_verdict: str = "REVIEW_REQUIRED",
    diff_summary: str = "",
) -> Dict[str, Any]:
    """Adds a gated action to the PENDING_APPROVAL queue for Web HUD review."""
    items = _load_queue()
    entry = {
        "id": uuid.uuid4().hex[:10],
        "command": command,
        "agent_id": agent_id or "unknown-agent",
        "files": files or [],
        "risk_verdict": risk_verdict,
        "diff_summary": diff_summary[:500],
        "status": "PENDING_APPROVAL",
        "created_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "resolved_at": None,
    }
    items.append(entry)
    _save_queue(items)
    return entry


def list_approvals(status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Lists approval queue items, optionally filtered by status."""
    items = _load_queue()
    if status:
        items = [i for i in items if i.get("status") == status]
    return list(reversed(items))


def get_approval(approval_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single approval record by ID."""
    for item in _load_queue():
        if item.get("id") == approval_id:
            return item
    return None


def resolve_approval(approval_id: str, decision: str) -> Optional[Dict[str, Any]]:
    """
    Resolves a PENDING_APPROVAL item with APPROVED, REJECTED, or FROZEN.
    If FROZEN, triggers Emergency Workstation Freeze immediately.
    """
    normalized = decision.strip().upper()
    if normalized not in ("APPROVED", "REJECTED", "FROZEN"):
        return None

    items = _load_queue()
    updated = None
    for item in items:
        if item.get("id") == approval_id:
            item["status"] = normalized
            item["resolved_at"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            updated = item
            break

    if updated is None:
        return None

    _save_queue(items)
    if normalized == "FROZEN":
        from git_oops.watchdog import freeze_workstation
        freeze_workstation(reason=f"HUD Emergency Freeze triggered on approval {approval_id}")
    return updated


def wait_for_hud_approval(
    approval_id: str,
    timeout: float = 120.0,
    poll_interval: float = 0.5,
) -> Tuple[bool, str]:
    """Polls the approval queue until resolved via Web HUD or timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        item = get_approval(approval_id)
        if not item:
            return False, f"HUD_APPROVAL_ERROR: Request '{approval_id}' not found."
        status = item.get("status", "PENDING_APPROVAL")
        if status == "APPROVED":
            return True, f"AFFIRMED_VIA_HUD ({approval_id})"
        if status in ("REJECTED", "FROZEN"):
            return False, f"HUD_APPROVAL_{status}: Operator {status.lower()} request '{approval_id}'."
        time.sleep(poll_interval)
    return False, f"HUD_APPROVAL_TIMEOUT: Request '{approval_id}' timed out after {int(timeout)}s."
