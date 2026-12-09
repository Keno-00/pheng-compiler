"""Self-hosting PhEng voice rejuicer, directive purity, and TENSE001 regression tests."""

from __future__ import annotations

import json

import pytest

from pheng_compiler import ProfileName, compile_text, get_register_brief
from pheng_compiler.cli import main as cli_main
from pheng_compiler.parser import parse_document
from pheng_compiler.rules import build_default_registry


@pytest.mark.parametrize("profile", list(ProfileName))
def test_every_register_brief_exemplar_passes_strict_self_hosting(profile: ProfileName) -> None:
    brief = get_register_brief(profile)
    good_res = compile_text(brief.exemplar_good, profile=profile, strict=True)
    assert good_res.passed is True, f"{profile.value} exemplar_good failed: {good_res.diagnostics}"
    assert good_res.exit_code == 0
    assert good_res.score.overall == 100

    bad_res = compile_text(brief.exemplar_bad, profile=profile, strict=True)
    assert bad_res.passed is False, f"{profile.value} exemplar_bad unexpectedly passed"


def test_all_registered_rule_agent_directives_pass_strict_pheng_self_hosting() -> None:
    registry = build_default_registry()
    assert len(registry.all_rules()) == 51
    for rule in registry.all_rules():
        for profile in ("technical", "general"):
            res = compile_text(rule.metadata.agent_directive, profile=profile, strict=True)
            assert res.passed is True, (
                f"{rule.metadata.code} directive failed in {profile}: {res.diagnostics}"
            )
            assert res.score.overall == 100


def test_cli_brief_human_and_json(capsys) -> None:
    rc_human = cli_main(["brief", "--profile", "academic", "--format", "human"])
    assert rc_human == 0
    human_out = capsys.readouterr().out
    assert "PhEng Register Brief (academic)" in human_out
    assert "Information Order:" in human_out

    rc_json = cli_main(["brief", "--profile", "academic-intl", "--format", "json"])
    assert rc_json == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["profile"] == "academic-intl"
    assert payload["exemplar_good"]
    assert len(payload["research_anchors"]) >= 3


def test_tense001_bold_adverb_and_list_item_regression() -> None:
    # Bolded adverb inside an auxiliary verb chain must stay one chain ("does replace").
    doc = parse_document("However, it does **not** replace positive voice guidance.")
    assert len(doc.sentences[0].verb_chains) == 1
    assert doc.sentences[0].verb_chains[0].head_verb == "replace"

    # Procedural checklist bullets and imperative openings must not trigger false TENSE001.
    checklist = (
        "Here are the changes included in this update:\n\n"
        "- **Core module**: Parses tokens, checks rules, and writes JSON scores.\n"
        "- **Verification step**: Runs checks, collects spans, and prints reports.\n\n"
        "Pair the MCP with a voice exemplar and recalibrate twitchy rules."
    )
    res = compile_text(checklist, profile="general", strict=True)
    assert not any(d.code == "TENSE001" for d in res.diagnostics)
