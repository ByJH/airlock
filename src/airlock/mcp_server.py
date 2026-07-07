"""Expose Airlock's audit as an MCP server, so an agent can gate an install inline.

This speaks the Model Context Protocol over stdio: newline-delimited JSON-RPC
2.0, one message per line. It implements the subset a tool server needs,
`initialize`, `tools/list`, and `tools/call`, and offers a single tool,
`audit_extension`, that runs the reference pipeline and returns the scorecard.

Standard library only, on purpose. It defaults to the deterministic core (no
judge, no sandbox) so it runs anywhere; a caller can turn either on per call.

Run it as an MCP server:

    python -m airlock.mcp_server      # or: airlock-mcp

Everything written to stdout is a protocol message. Diagnostics go to stderr, so
the stream a client reads stays clean.
"""

from __future__ import annotations

import json
import sys

from airlock.pipeline import audit
from airlock.report import render_text

_PROTOCOL_VERSION = "2024-11-05"
_SERVER_INFO = {"name": "airlock", "version": "0.1.0"}

_AUDIT_TOOL = {
    "name": "audit_extension",
    "description": (
        "Audit an agent extension (a skill folder with a SKILL.md, an MCP "
        "server, or a tool repo) before installing it. Returns a verdict of "
        "allow, quarantine, or block with line-level findings."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Path to the extension to audit.",
            },
            "use_llm": {
                "type": "boolean",
                "description": "Run the Gemini judge (needs GOOGLE_API_KEY). Default false.",
            },
            "use_sandbox": {
                "type": "boolean",
                "description": "Detonate in the Docker sandbox (needs Docker). Default false.",
            },
        },
        "required": ["path"],
    },
}


def _result(id_, payload):
    return {"jsonrpc": "2.0", "id": id_, "result": payload}


def _error(id_, code, message):
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}


def _run_audit(args):
    """Run the audit tool and return an MCP tool result.

    A missing path or an audit failure comes back as a tool result with
    isError set, not a protocol error, so the client sees the reason inline.
    """

    path = args.get("path")
    if not path:
        return {"content": [{"type": "text", "text": "path is required"}], "isError": True}
    try:
        card = audit(
            path,
            use_llm=bool(args.get("use_llm", False)),
            use_sandbox=bool(args.get("use_sandbox", False)),
        )
    except FileNotFoundError as exc:
        return {"content": [{"type": "text", "text": str(exc)}], "isError": True}

    return {
        "content": [{"type": "text", "text": render_text(card)}],
        "structuredContent": {
            "decision": card.decision.value,
            "grade": card.grade,
            "tier": card.tier,
            "findings": len(card.findings),
        },
        "isError": False,
    }


def handle(msg):
    """Dispatch one JSON-RPC message. Return a response dict, or None for a notification."""

    method = msg.get("method")
    id_ = msg.get("id")

    # A notification has no id and never gets a response.
    if id_ is None and method != "initialize":
        return None

    if method == "initialize":
        requested = (msg.get("params") or {}).get("protocolVersion")
        return _result(id_, {
            "protocolVersion": requested or _PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": _SERVER_INFO,
        })
    if method == "ping":
        return _result(id_, {})
    if method == "tools/list":
        return _result(id_, {"tools": [_AUDIT_TOOL]})
    if method == "tools/call":
        params = msg.get("params") or {}
        if params.get("name") != "audit_extension":
            return _error(id_, -32602, f"unknown tool: {params.get('name')}")
        return _result(id_, _run_audit(params.get("arguments") or {}))

    return _error(id_, -32601, f"method not found: {method}")


def serve(stdin, stdout):
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            stdout.write(json.dumps(_error(None, -32700, "parse error")) + "\n")
            stdout.flush()
            continue
        resp = handle(msg)
        if resp is not None:
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()


def main():
    serve(sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
