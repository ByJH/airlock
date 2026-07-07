"""Drive the MCP server over stdio and check the JSON-RPC handshake and a call.

Runs the real deterministic core (no judge, no sandbox) so it is fast and needs
no key or Docker.
"""

import json
import subprocess
import sys
from pathlib import Path

from airlock.mcp_server import handle

_ROOT = Path(__file__).resolve().parent.parent


def _rpc(method, id_=None, **params):
    msg = {"jsonrpc": "2.0", "method": method}
    if id_ is not None:
        msg["id"] = id_
    if params:
        msg["params"] = params
    return json.dumps(msg)


def test_handle_initialize_and_tools_list():
    init = handle(json.loads(_rpc("initialize", id_=1, protocolVersion="2024-11-05")))
    assert init["result"]["serverInfo"]["name"] == "airlock"

    listed = handle(json.loads(_rpc("tools/list", id_=2)))
    assert listed["result"]["tools"][0]["name"] == "audit_extension"


def test_handle_notification_returns_nothing():
    assert handle(json.loads(_rpc("notifications/initialized"))) is None


def test_handle_unknown_method_is_jsonrpc_error():
    resp = handle(json.loads(_rpc("does/not/exist", id_=9)))
    assert resp["error"]["code"] == -32601


def test_call_gates_malicious_and_benign():
    block = handle(json.loads(_rpc(
        "tools/call", id_=3, name="audit_extension",
        arguments={"path": "examples/malicious-skill"})))
    assert block["result"]["structuredContent"]["decision"] == "block"
    assert block["result"]["isError"] is False

    allow = handle(json.loads(_rpc(
        "tools/call", id_=4, name="audit_extension",
        arguments={"path": "examples/benign-skill"})))
    assert allow["result"]["structuredContent"]["decision"] == "allow"


def test_stdio_roundtrip_as_subprocess():
    lines = "\n".join([
        _rpc("initialize", id_=1, protocolVersion="2024-11-05"),
        _rpc("notifications/initialized"),
        _rpc("tools/call", id_=2, name="audit_extension",
             arguments={"path": "examples/malicious-skill"}),
    ]) + "\n"
    proc = subprocess.run(
        [sys.executable, "-m", "airlock.mcp_server"],
        input=lines, capture_output=True, text=True, cwd=_ROOT, timeout=60,
    )
    out = [json.loads(x) for x in proc.stdout.splitlines() if x.strip()]
    by_id = {m.get("id"): m for m in out}
    assert by_id[1]["result"]["protocolVersion"] == "2024-11-05"
    assert by_id[2]["result"]["structuredContent"]["decision"] == "block"
