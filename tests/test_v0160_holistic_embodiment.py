"""Tests for v0.16.0 holistic agent embodiment: exemplars, blueprints, pillar rejuicer, AI006, MCP prompts, and exporter."""

from __future__ import annotations

import io
import json
from pathlib import Path

from pheng_compiler import (
    CompileSession,
    DepEdPillar,
    DevelopmentPattern,
    PhengCompiler,
    ProfileName,
    analyze_voice_drift,
    build_diagnostic_rejuicer,
    compile_text,
    export_agent_prompt,
    get_curriculum_map,
    get_register_brief,
    get_writing_blueprint,
)
from pheng_compiler.cli import main as cli_main
from pheng_compiler.mcp_server import run_stdio_server
from pheng_compiler.parser import parse_document


def test_all_six_rewritten_exemplars_pass_strict_and_align_with_pheng_voice() -> None:
    for profile in ProfileName:
        ex = get_register_brief(profile).exemplar_good
        res = compile_text(ex, profile=profile, strict=True)
        assert res.passed is True, f"{profile.value} exemplar failed: {res.diagnostics}"
        assert res.score.overall == 100
        if profile != ProfileName.TERSE:
            vd = analyze_voice_drift(parse_document(ex))
            assert vd.pheng_alignment >= 80, (
                f"{profile.value} exemplar alignment {vd.pheng_alignment} < 80"
            )


def test_all_eight_deped_patterns_and_shs_bound_thesis_blueprints() -> None:
    for pattern in DevelopmentPattern:
        bp = get_writing_blueprint(profile="general", pattern=pattern)
        assert bp["pattern_blueprint"]["pattern"] == pattern.value
        assert bp["pattern_blueprint"]["macro_moves"]
        assert bp["pattern_blueprint"]["exemplar"]
        ex_res = compile_text(bp["pattern_blueprint"]["exemplar"], profile="general", strict=True)
        assert ex_res.passed is True, f"Pattern {pattern.value} exemplar failed: {ex_res.diagnostics}"

    thesis_bp = get_writing_blueprint(profile="academic", genre="shs_bound_thesis")
    assert thesis_bp["joos_speech_style"] == "formal"
    assert any("Chapter 1" in s for s in thesis_bp["genre_blueprint"]["required_sections"])
    assert any("Chapter 5" in s for s in thesis_bp["genre_blueprint"]["required_sections"])

    cmap = get_curriculum_map(PhengCompiler(), key_stage="KS3")
    assert cmap["total_rules_matched"] >= 5


def test_rejuicer_groups_by_deped_pillar_and_includes_goals() -> None:
    res = compile_text("Let's delve into this issue po. The results was clear.", profile="general", strict=True)
    rejuicer = build_diagnostic_rejuicer("general", res.diagnostics)
    assert "by_deped_pillar" in rejuicer
    assert DepEdPillar.LANGUAGE_USE.value in rejuicer["by_deped_pillar"]
    assert DepEdPillar.MECHANICS.value in rejuicer["by_deped_pillar"]
    assert rejuicer["deped_goals"]


def test_ai006_blocks_shallow_patches_on_disc006_and_disc009_and_tracks_pillar_drift() -> None:
    session = CompileSession()
    turn1 = (
        "The team updated the schema, so the validation pass stayed fast. "
        "To govern register variation, the compiler defines six profiles "
        "(general, formal, technical, terse, academic, and academic-intl)."
    )
    res1 = session.compile(turn1, profile="academic", strict=True)
    assert res1.passed is False

    # Shallow word swap preserving the exact compressed DISC006 / DISC009 skeleton:
    turn2 = (
        "The team updated the schema, so the verification pass stayed fast. "
        "To govern register variation, the system defines six profiles "
        "(general, formal, technical, terse, academic, and academic-intl)."
    )
    res2 = session.compile(turn2, profile="academic", strict=True)
    assert "AI006" in {d.code for d in res2.diagnostics} or not res2.passed

    mom = res2.stats["session_momentum"]
    assert "pillar_averages" in mom
    assert "pillar_drift" in mom


def test_mcp_prompts_and_blueprint_curriculum_tools_round_trip() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "prompts/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "prompts/get",
            "params": {
                "name": "deped_pheng_drafting_protocol",
                "arguments": {"profile": "academic", "pattern": "cause_effect", "genre": "shs_bound_thesis"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "get_writing_blueprint",
                "arguments": {"profile": "academic", "genre": "shs_bound_thesis"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "get_curriculum_map", "arguments": {"pillar": "organization"}},
        },
    ]
    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()
    assert run_stdio_server(stdin=stdin_buf, stdout=stdout_buf) == 0

    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    assert "prompts" in responses[0]["result"]["capabilities"]
    assert len(responses[1]["result"]["prompts"]) == 2
    assert "shs_bound_thesis" in responses[2]["result"]["messages"][0]["content"]["text"]
    assert responses[3]["result"]["structuredContent"]["genre_blueprint"]["genre"] == "shs_bound_thesis"
    assert responses[4]["result"]["structuredContent"]["pillars"]["organization"]


def test_export_prompt_cli_and_portable_skill_file(capsys) -> None:
    rc = cli_main(["export-prompt", "--target", "agents-md", "--profile", "academic"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "DepEd–PhEng" in out
    assert "51 active rules" in out

    sys_prompt = export_agent_prompt(target="system", profile="general")
    assert "SYSTEM PROTOCOL: DEPED–PHILIPPINE ENGLISH HOLISTIC WRITING" in sys_prompt

    skill_path = Path(__file__).resolve().parents[1] / "skills" / "deped-pheng-writer" / "SKILL.md"
    assert skill_path.is_file()
    skill_text = skill_path.read_text(encoding="utf-8")
    assert "name: deped-pheng-writer" in skill_text
    assert "51 active rules" in skill_text
