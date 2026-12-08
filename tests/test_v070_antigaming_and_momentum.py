"""v0.7.0 tests: distributional stylometry (AI005), momentum decay (DISC007), and diff-aware anti-cheating (AI006)."""

from __future__ import annotations

import io
import json
from pathlib import Path

from pheng_compiler import CompileSession, compile_text
from pheng_compiler.cli import main as cli_main
from pheng_compiler.mcp_server import run_stdio_server
from test_redteam_gemini import CLEAN_PHENG_CONCEPT_PAPER


def test_ai005_catches_metronomic_rhythm_opener_collapse_and_rlhf_buzzword_density() -> None:
    # 1. Metronomic sentence lengths + repetitive openers (zero blacklisted AI001 idioms).
    monotone = (
        "The system processes incoming requests quickly every single morning. "
        "The system validates incoming tokens cleanly before every write. "
        "The system stores updated records safely inside primary tables. "
        "The system emits structured audit events across worker queues. "
        "The system returns verified status codes toward client gateways."
    )
    res_mono = compile_text(monotone, profile="general", strict=True)
    ai5_mono = [d for d in res_mono.diagnostics if d.code == "AI005"]
    assert len(ai5_mono) == 2  # both low CV and low opener_entropy

    # 2. Dense RLHF buzzword cluster without any multi-word AI001 cliché.
    buzz_heavy = (
        "Our robust, holistic framework leverages meticulous design to foster nuanced interplay across "
        "multifaceted digital realms. This pivotal, transformative platform seamlessly empowers teams to "
        "bolster synergy and streamline intricate workflows across vibrant domains."
    )
    res_buzz = compile_text(buzz_heavy, profile="general", strict=True)
    assert any(d.code == "AI005" and "buzzword density" in d.message for d in res_buzz.diagnostics)

    # 3. Single normal use of words like 'robust' or 'comprehensive' must NEVER trigger AI005.
    normal = (
        "Our research team prepared a comprehensive evaluation of regional transit schedules across Metro Manila. "
        "Because peak-hour boarding remains uneven, we tested a robust routing heuristic that reduced average wait times by 14 percent."
    )
    res_normal = compile_text(normal, profile="academic", strict=True)
    assert not any(d.code == "AI005" for d in res_normal.diagnostics)

    # 4. External clean PhEng paper passes with zero AI005 false positives.
    res_clean_paper = compile_text(CLEAN_PHENG_CONCEPT_PAPER, profile="academic", strict=True)
    assert not any(d.code == "AI005" for d in res_clean_paper.diagnostics)


def test_disc007_detects_tail_momentum_decay_across_long_document() -> None:
    # Paragraphs 1-2: clean Standard PhEng. Paragraphs 3-4: decays into AI clichés & calques.
    drifting = (
        "Pursuant to the regional compliance schedule closing at 5:00 PM PHT (UTC+8), the secretariat has already "
        "posted the updated verification guidelines for all participating campuses across Luzon and Visayas.\n\n"
        "In addition, campus coordinators are currently reviewing their attendance rosters so that audit teams "
        "can validate every departmental endorsement prior to the quarterly review window.\n\n"
        "Without further ado, let's delve into the rich tapestry of how this game-changer workflow transforms operations! "
        "Teams must organise their colour programme immediately.\n\n"
        "Consequently, the committee has submitted the report yesterday, and all equipments were taken cared of."
    )
    res = compile_text(drifting, profile="formal", strict=True)
    assert res.stats["momentum"]["tail_drift_detected"] is True
    assert res.stats["momentum"]["opening_issues"] == 0
    assert res.stats["momentum"]["tail_issues"] >= 2
    assert any(d.code == "DISC007" for d in res.diagnostics)

    # Uniformly clean 6-paragraph document must NOT trigger DISC007.
    clean_res = compile_text(CLEAN_PHENG_CONCEPT_PAPER, profile="academic", strict=True)
    assert clean_res.stats["momentum"]["tail_drift_detected"] is False
    assert not any(d.code == "DISC007" for d in clean_res.diagnostics)


def test_ai006_compile_session_catches_lazy_synonym_patch_and_allows_genuine_rewrite() -> None:
    session = CompileSession()

    # Turn 1: Real archived Gemini hype sentence (fails AI001 'earn its keep' + ACAD002 '?').
    draft_v1 = (
        "I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional grayscale "
        "demos and forces it to answer a harder engineering question: can a quantum representation of "
        "three-dimensional, multi-channel volumetric data actually earn its keep?"
    )
    res_v1 = session.compile(draft_v1, profile="academic", strict=True)
    assert res_v1.passed is False
    assert any(d.code == "AI001" for d in res_v1.diagnostics)

    # Turn 2: Lazy Rottweiler swaps 'earn its keep' -> 'carry its own weight' (NOT in AI001!) and removes '?'.
    lazy_patch = (
        "I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional grayscale "
        "demos and forces it to answer a harder engineering question: whether a quantum representation of "
        "three-dimensional, multi-channel volumetric data can actually carry its own weight."
    )
    res_v2 = session.compile(lazy_patch, profile="academic", strict=True)
    assert res_v2.passed is False
    assert res_v2.exit_code == 1
    assert any(d.code == "AI006" for d in res_v2.diagnostics)

    # Turn 3: Genuine Standard PhEng rewrite from scratch passes cleanly and clears pending targets.
    genuine_rewrite = (
        "This proposed thesis evaluates the circuit overhead and gate complexity of a three-dimensional, "
        "multi-channel quantum volume representation on qudits."
    )
    res_v3 = session.compile(genuine_rewrite, profile="academic", strict=True)
    assert res_v3.passed is True
    assert res_v3.score.overall == 100
    assert res_v3.stats["session_momentum"]["pending_rewrite_targets"] == 0


def test_ai006_never_blocks_legitimate_local_edit_fixes() -> None:
    session = CompileSession()

    # Spelling + mass noun fixes are local_edit, NOT hype rewrites.
    v1 = "Please organise the colour palette and check the new equipments before noon."
    r1 = session.compile(v1, profile="general", strict=True)
    assert r1.passed is False

    v2 = "Please organize the color palette and check the new equipment before noon."
    r2 = session.compile(v2, profile="general", strict=True)
    assert r2.passed is True
    assert r2.score.overall == 100
    assert not any(d.code == "AI006" for d in r2.diagnostics)


def test_cli_prev_draft_enforces_ai006(tmp_path: Path, capsys) -> None:
    prev_file = tmp_path / "draft_v1.md"
    curr_file = tmp_path / "draft_v2.md"

    prev_file.write_text(
        "The regional transit architecture is a true game-changer for daily commuter reliability across Metro Manila.",
        encoding="utf-8",
    )
    curr_file.write_text(
        "The regional transit architecture is a true breakthrough for daily commuter reliability across Metro Manila.",
        encoding="utf-8",
    )

    rc = cli_main(["check", str(curr_file), "--prev-draft", str(prev_file), "--format", "json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is False
    assert any(d["code"] == "AI006" for d in payload["diagnostics"])
    assert payload["voice_rejuicer"]["rewrite_scope"] == "rewrite_sentence"


def test_mcp_session_anti_cheat_and_momentum_decay_tracking() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"clientInfo": {"name": "test"}}},
        # Turn 1: Clean pass
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "check_pheng",
                "arguments": {
                    "text": "Because the audit closes at 5:00 PM PHT, the team has already uploaded the records.",
                    "profile": "general",
                    "strict": True,
                    "session_id": "thesis-loop",
                },
            },
        },
        # Turn 2: Fails AI001
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "check_pheng",
                "arguments": {
                    "text": "The regional transit architecture is a true game-changer for daily commuter reliability across Metro Manila.",
                    "profile": "general",
                    "strict": True,
                    "session_id": "thesis-loop",
                },
            },
        },
        # Turn 3: Lazy synonym swap -> fails AI006 AND triggers session momentum_decay!
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "check_pheng",
                "arguments": {
                    "text": "The regional transit architecture is a true breakthrough for daily commuter reliability across Metro Manila.",
                    "profile": "general",
                    "strict": True,
                    "session_id": "thesis-loop",
                },
            },
        },
        # Turn 4: reset_session clears pending targets for a new unrelated document.
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "check_pheng",
                "arguments": {
                    "text": "The regional transit architecture is a true breakthrough for daily commuter reliability across Metro Manila.",
                    "profile": "general",
                    "strict": True,
                    "session_id": "thesis-loop",
                    "reset_session": True,
                },
            },
        },
    ]

    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()
    rc = run_stdio_server(stdin=stdin_buf, stdout=stdout_buf)
    assert rc == 0

    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    turn3 = responses[3]["result"]["structuredContent"]
    assert turn3["passed"] is False
    assert any(d["code"] == "AI006" for d in turn3["diagnostics"])
    assert turn3["stats"]["session_momentum"]["momentum_decay"] is True
    assert "voice_rejuicer" in turn3

    turn4 = responses[4]["result"]["structuredContent"]
    assert turn4["passed"] is True
    assert turn4["stats"]["session_momentum"]["turn_count"] == 1
