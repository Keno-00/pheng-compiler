"""End-to-end tests for the CLI and stdio JSON-RPC MCP server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from pheng_compiler.cli import main as cli_main
from pheng_compiler.mcp_server import run_stdio_server


def test_cli_check_explain_and_rules(tmp_path: Path, capsys) -> None:
    bad_file = tmp_path / "bad.md"
    bad_file.write_text("Let's delve into this po.", encoding="utf-8")

    rc_bad = cli_main(["check", str(bad_file), "--format", "json"])
    assert rc_bad == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is False
    assert any(d["code"] == "PUR001" for d in payload["diagnostics"])
    assert "voice_rejuicer" in payload
    assert payload["voice_rejuicer"]["targeted_tips"]

    good_file = tmp_path / "good.md"
    good_file.write_text(
        "Thank you for your note. We have already updated the records for your reference.",
        encoding="utf-8",
    )
    rc_good = cli_main(["check", str(good_file), "--format", "json"])
    assert rc_good == 0
    good_payload = json.loads(capsys.readouterr().out)
    assert good_payload["passed"] is True

    rc_rules = cli_main(["rules", "--format", "json"])
    assert rc_rules == 0
    rules_list = json.loads(capsys.readouterr().out)
    assert len(rules_list) == 51

    rc_explain = cli_main(["explain", "ACAD001", "--format", "json"])
    assert rc_explain == 0
    explain_payload = json.loads(capsys.readouterr().out)
    assert explain_payload["code"] == "ACAD001"
    assert explain_payload["evidence_tier"] == "pheng_linguistics"
    assert len(explain_payload["citations"]) >= 1


def test_mcp_stdio_round_trip() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"clientInfo": {"name": "test"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "check_pheng",
                "arguments": {"text": "Please wait muna po.", "profile": "general"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "explain_rule", "arguments": {"code": "TENSE005"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "get_register_brief", "arguments": {"profile": "academic"}},
        },
    ]
    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()

    rc = run_stdio_server(stdin=stdin_buf, stdout=stdout_buf)
    assert rc == 0

    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    assert len(responses) == 5
    assert responses[0]["id"] == 1
    assert responses[0]["result"]["serverInfo"]["name"] == "pheng-compiler"
    assert responses[0]["result"]["serverInfo"]["version"] == "0.16.0"

    tool_names = {t["name"] for t in responses[1]["result"]["tools"]}
    assert tool_names == {
        "check_pheng",
        "explain_rule",
        "list_rules",
        "get_register_brief",
        "get_writing_blueprint",
        "get_curriculum_map",
    }

    check_result = responses[2]["result"]["structuredContent"]
    assert check_result["passed"] is False
    assert any(d["code"] == "PUR001" for d in check_result["diagnostics"])
    assert "voice_rejuicer" in check_result
    assert check_result["voice_rejuicer"]["profile"] == "general"
    assert check_result["voice_rejuicer"]["exemplar_good"]
    assert check_result["voice_rejuicer"]["targeted_tips"]

    explain_result = responses[3]["result"]["structuredContent"]
    assert explain_result["code"] == "TENSE005"

    brief_result = responses[4]["result"]["structuredContent"]
    assert brief_result["profile"] == "academic"
    assert brief_result["exemplar_good"]
    assert len(brief_result["research_anchors"]) >= 1
