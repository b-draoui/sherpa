import io
import json

from sherpa import mcp_server as m


def test_initialize_handshake():
    resp = m.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert resp["result"]["protocolVersion"] == m.PROTOCOL_VERSION
    assert resp["result"]["serverInfo"]["name"] == "sherpa"


def test_initialized_notification_has_no_response():
    assert m.handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_tools_list_exposes_every_tool():
    resp = m.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = {t["name"] for t in resp["result"]["tools"]}
    assert names == set(m.TOOLS)
    for tool in resp["result"]["tools"]:
        assert "inputSchema" in tool and "description" in tool


def test_unknown_tool_is_reported():
    resp = m.handle_request({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "nope", "arguments": {}},
    })
    assert "error" in resp


def test_tool_call_reads_a_playbook():
    resp = m.handle_request({
        "jsonrpc": "2.0", "id": 4, "method": "tools/call",
        "params": {"name": "sherpa_playbook", "arguments": {"id": "smb-enumeration"}},
    })
    text = resp["result"]["content"][0]["text"]
    assert "SMB" in text and resp["result"].get("isError") is not True


def test_tool_error_is_caught_not_raised():
    resp = m.handle_request({
        "jsonrpc": "2.0", "id": 5, "method": "tools/call",
        "params": {"name": "sherpa_status", "arguments": {"room": "no-such-room-xyz"}},
    })
    assert resp["result"]["isError"] is True


def test_unknown_method_errors_for_requests():
    resp = m.handle_request({"jsonrpc": "2.0", "id": 9, "method": "bogus"})
    assert resp["error"]["code"] == -32601


def test_serve_loop_roundtrip():
    stdin = io.StringIO(
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + "\n"
    )
    stdout = io.StringIO()
    m.serve(stdin, stdout)
    lines = [json.loads(x) for x in stdout.getvalue().splitlines()]
    assert lines[0]["result"]["serverInfo"]["name"] == "sherpa"
    assert {t["name"] for t in lines[1]["result"]["tools"]} == set(m.TOOLS)
