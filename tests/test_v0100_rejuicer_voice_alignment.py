"""v0.10.0 tests: verify all prose RegisterBrief exemplars score strongly Human PhEng on voice_model."""

from __future__ import annotations

import pytest

from pheng_compiler import ProfileName, analyze_voice_drift, compile_text, get_register_brief
from pheng_compiler.parser import parse_document


@pytest.mark.parametrize(
    "profile",
    [
        ProfileName.GENERAL,
        ProfileName.FORMAL,
        ProfileName.TECHNICAL,
        ProfileName.ACADEMIC,
        ProfileName.ACADEMIC_INTL,
    ],
)
def test_all_prose_register_brief_exemplars_align_with_corpus_human_pheng_model(
    profile: ProfileName,
) -> None:
    brief = get_register_brief(profile)
    res = compile_text(brief.exemplar_good, profile=profile, strict=True)
    assert res.passed is True, f"{profile.value} failed strict compile: {res.diagnostics}"
    assert res.score.overall == 100

    drift = analyze_voice_drift(parse_document(brief.exemplar_good))
    assert drift.ai_voice_probability < 0.35, (
        f"{profile.value} exemplar_good drifted too close to AI voice: "
        f"p_ai={drift.ai_voice_probability:.3f}, signals={drift.top_ai_signals}"
    )
    assert drift.pheng_alignment >= 65
