"""v0.9.0 tests: corpus-calibrated statistical PhEng-vs-AI voice model (voice_model.py & AI007)."""

from __future__ import annotations

import time
from pathlib import Path

from pheng_compiler import analyze_voice_drift, compile_text
from pheng_compiler.parser import parse_document
from test_redteam_gemini import CLEAN_PHENG_CONCEPT_PAPER


def test_voice_model_zero_false_positives_on_held_out_external_filipino_prose() -> None:
    held_out_samples = [
        (
            "general",
            "Mass promotions of students and lowering of grading standards are being abolished. "
            "The best teachers are being assigned to Grades 1 to 3 in the public school system. "
            "According to Department of Education Secretary Sonny Angara, these are among the moves "
            "being undertaken by DepEd to address the large number of struggling readers particularly in Grades 1 to 3.",
        ),
        (
            "academic",
            "The Philippine component of the International Corpus of English has been completed, "
            "and is now available in two CD-ROMs. This paper presents an overview of the Philippine "
            "component, one of 20 country or regional corpora under the ICE.",
        ),
        (
            "academic",
            "In this study, the food preferences of 100 University of the Philippines Diliman undergraduate "
            "students and their choice of on-campus food service providers were investigated using a "
            "mixed-method approach. Key findings showed that social dynamics strongly influence food "
            "preferences, especially when peers are present. In terms of budget constraints, affordability "
            "forces respondents to choose less costly, but frequently less nutritious food. Furthermore, "
            "convenience was ranked higher by respondents than quality and nutrition.",
        ),
        ("academic", CLEAN_PHENG_CONCEPT_PAPER),
    ]

    for prof, text in held_out_samples:
        res = compile_text(text, profile=prof, strict=True)
        vd = res.stats["voice_drift"]
        assert vd["ai_voice_probability"] < 0.50, f"Unexpected high AI prob on human sample: {vd}"
        assert not any(d.code == "AI007" for d in res.diagnostics)


def test_ai007_flags_composite_ai_voice_with_auditable_structural_signals() -> None:
    ai_draft = (
        "When it comes to distributed platforms, many people assume latency matters most. "
        "Far from being merely a monitor, this toolkit empowers teams to streamline intricate workflows "
        "in a seamless workspace so engineers can ship faster! "
        "Regular check-ins also build trust while allowing developers to surface blockers before deadlines slip."
    )
    res = compile_text(ai_draft, profile="general", strict=True)
    assert res.passed is False
    ai7 = [d for d in res.diagnostics if d.code == "AI007"]
    assert len(ai7) == 1
    assert res.stats["voice_drift"]["ai_voice_probability"] >= 0.72
    assert res.stats["voice_drift"]["top_ai_signals"]


def test_voice_model_distinguishes_trailing_verb_ai_voice_from_nominal_end_weight() -> None:
    ai_tail = (
        "Create+ currently drafts videos, articles, and custom media pitches inside one shared workspace "
        "so communications teams can publish faster. Regular check-ins also build trust across time zones "
        "while allowing engineers to surface blockers before deadlines slip. Automated dashboards keep "
        "stakeholders aligned, ensuring every release delivers measurable value seamlessly."
    )
    pheng_nominal = (
        "From a single press release, Create+ drafts videos, articles, and targeted media pitches in one "
        "shared workspace for faster publication. In addition, regular team check-ins strengthen "
        "coordination across time zones and provide a direct channel for early issue reports ahead of "
        "project deadlines. Consequently, release schedules remain predictable across regional units."
    )

    rep_ai = analyze_voice_drift(parse_document(ai_tail))
    rep_ph = analyze_voice_drift(parse_document(pheng_nominal))
    assert rep_ai.ai_voice_probability >= 0.72
    assert rep_ph.ai_voice_probability <= 0.35
    assert rep_ph.pheng_alignment > rep_ai.pheng_alignment + 35


def test_overloaded_enum_regex_completes_in_linear_time_on_masked_markdown() -> None:
    """Space-masked code spans inside comma lists must never cause ReDoS backtracking."""
    synthetic = "This pipeline supports checks" + (",          " * 25) + " and reporting for teams."
    t0 = time.perf_counter()
    res_syn = compile_text(synthetic, profile="technical", strict=True)
    assert res_syn.score.overall >= 0
    assert (time.perf_counter() - t0) < 1.0

    readme = Path(__file__).resolve().parents[1] / "README.md"
    t1 = time.perf_counter()
    res_doc = compile_text(readme.read_text(encoding="utf-8"), profile="technical", strict=True)
    assert res_doc.score.overall >= 0
    assert (time.perf_counter() - t1) < 1.0
