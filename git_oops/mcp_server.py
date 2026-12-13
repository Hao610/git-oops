"""
Git-Oops Native Model Context Protocol (MCP) Server
Allows Claude Desktop, Cursor, Windsurf, and Antigravity to attach to git-oops.
Speaks standard JSON-RPC 2.0 over stdio without any external networking baggage.
"""

import sys
import json
from typing import Any
from git_oops.firewall import check_command_safety
from git_oops.squeezer import compress_traceback
from git_oops.engine import diagnose_and_patch
from git_oops.hooks import run_l3_preflight
from git_oops.polyglot import check_polyglot_complexity
from git_oops.sentinel import check_nesting_and_complexity

MCP_TOOLS = [
    {
        "name": "git_oops_diagnose",
        "description": "Analyzes a terminal crash traceback, roasts the code, and generates a surgical git diff patch.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Target file path"},
                "error": {"type": "string", "description": "Crash traceback or exception message"}
            },
            "required": ["filepath", "error"]
        }
    },
    {
        "name": "git_oops_safe_exec",
        "description": "Runs a shell command through the Blast-Radius firewall, preventing destructive deletions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Command line to execute"}
            },
            "required": ["command"]
        }
    },
    {
        "name": "git_oops_squeezer",
        "description": "Compresses noisy multi-thousand line terminal output into high-density context and redacts secrets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "raw_logs": {"type": "string", "description": "Raw noisy logs"}
            },
            "required": ["raw_logs"]
        }
    },
    {
        "name": "oops_preflight",
        "description": "Runs L1-L8 pre-commit security and anti-slop pre-flight checks on staged git changes before committing.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "oops_verify_gate",
        "description": "Checks a source file against L4 complexity, nesting depth, function length, and polyglot cheat-bypass gates.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Path to source file to verify"}
            },
            "required": ["filepath"]
        }
    }
]


def _call_verify_gate(fp: str) -> list:
    try:
        with open(fp, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
        if fp.endswith(".py"):
            ok, reason = check_nesting_and_complexity(src)
            return [{"type": "text", "text": json.dumps({"passed": ok, "file": fp, "reason": reason})}]
        ok, violations = check_polyglot_complexity(src, fp)
        return [{"type": "text", "text": json.dumps({"passed": ok, "file": fp, "violations": violations})}]
    except Exception as ex:
        return [{"type": "text", "text": json.dumps({"passed": False, "error": str(ex)})}]


def _handle_tool_call(tool_name: str, args: dict) -> list:
    if tool_name == "git_oops_safe_exec":
        cmd = args.get("command", "")
        safe, reason = check_command_safety(cmd)
        return [{"type": "text", "text": json.dumps({"allowed": safe, "reason": reason})}]
    if tool_name == "git_oops_squeezer":
        logs = args.get("raw_logs", "")
        compressed = compress_traceback(logs)
        return [{"type": "text", "text": compressed}]
    if tool_name == "oops_preflight":
        passed, violations, report = run_l3_preflight()
        return [{"type": "text", "text": json.dumps({"passed": passed, "violations_count": len(violations), "violations": violations, "report": report})}]
    if tool_name == "oops_verify_gate":
        return _call_verify_gate(args.get("filepath", ""))
    if tool_name == "git_oops_diagnose":
        fp = args.get("filepath", "")
        err = args.get("error", "")
        try:
            with open(fp, "r", encoding="utf-8") as f:
                code_ctx = f.read()
            diag = diagnose_and_patch(err, code_ctx, fp)
            return [{"type": "text", "text": json.dumps(diag)}]
        except Exception as ex:
            return [{"type": "text", "text": json.dumps({"error": str(ex)})}]
    return [{"type": "text", "text": f"Unknown tool: {tool_name}"}]


def _dispatch_mcp_rpc(method: str, params: dict, req_id: Any) -> dict:
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "git-oops", "version": "1.3.0"}
            }
        }
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": MCP_TOOLS}
        }
    if method == "tools/call":
        content = _handle_tool_call(params.get("name", ""), params.get("arguments", {}))
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": content}
        }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {}
    }


def run_mcp_server():
    """Stdio JSON-RPC loop for Model Context Protocol agents."""
    sys.stderr.write("⚡ [GIT-OOPS MCP SERVER] Active and listening on stdio (JSON-RPC 2.0)...\n")
    sys.stderr.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        res = _dispatch_mcp_rpc(req.get("method", ""), req.get("params", {}), req.get("id"))
        sys.stdout.write(json.dumps(res) + "\n")
        sys.stdout.flush()
