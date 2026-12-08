"""v0.8.0 tests: trailing AI benefit tails (DISC008), nominal end-weight, and external-text syntax/AI003 fixes."""

from __future__ import annotations

from pheng_compiler import compile_text
from test_redteam_gemini import CLEAN_PHENG_CONCEPT_PAPER


def test_disc008_catches_trailing_benefit_clauses_and_weak_verb_endings() -> None:
    # Exact AI-voice rewrites that slipped past v0.7.0!
    quote1 = (
        "Create+ currently drafts videos, articles, and custom media pitches inside one shared "
        "workspace so communications teams can publish faster."
    )
    r1 = compile_text(quote1, profile="general", strict=True)
    assert r1.passed is False
    assert any(d.code == "DISC008" for d in r1.diagnostics)

    quote2 = (
        "Regular check-ins also build trust across time zones while allowing engineers "
        "to surface blockers before deadlines slip."
    )
    r2 = compile_text(quote2, profile="general", strict=True)
    assert r2.passed is False
    disc8 = [d for d in r2.diagnostics if d.code == "DISC008"]
    assert len(disc8) >= 1

    # Nominal end-weight Standard PhEng versions pass 100/100 cleanly.
    clean1 = (
        "Create+ drafts videos, articles, and targeted media pitches in one shared workspace "
        "for faster publication."
    )
    rc1 = compile_text(clean1, profile="general", strict=True)
    assert rc1.passed is True
    assert rc1.score.overall == 100

    clean2 = (
        "Regular check-ins also build trust across time zones and give engineers a direct channel "
        "for early issue reports ahead of project deadlines."
    )
    rc2 = compile_text(clean2, profile="general", strict=True)
    assert rc2.passed is True
    assert rc2.score.overall == 100


def test_v080_external_fixes_platform_analyses_and_targeted_participle() -> None:
    pr = (
        "The platform analyses real-time industry trending topics using AI, augmenting intuition "
        "with actionable data and driving a robust, holistic campaign strategy."
    )
    res = compile_text(pr, profile="general", strict=True)
    codes = {d.code for d in res.diagnostics}
    assert {"AI003", "DISC008"}.issubset(codes)

    # 'targeted media pitches' must not falsely trigger TENSE001/TENSE002.
    targeted = (
        "From a single press release, Create+ drafts videos, articles, and targeted media pitches "
        "in one shared workspace for faster publication."
    )
    res_t = compile_text(targeted, profile="general", strict=True)
    assert res_t.passed is True
    assert res_t.diagnostics == ()


def test_disc008_zero_false_positives_on_human_philippine_prose() -> None:
    philstar = (
        "Mass promotions of students and lowering of grading standards are being abolished. "
        "The best teachers are being assigned to Grades 1 to 3 in the public school system. "
        "According to Department of Education Secretary Sonny Angara, these are among the moves "
        "being undertaken by DepEd to address the large number of struggling readers particularly in Grades 1 to 3."
    )
    assert compile_text(philstar, profile="general", strict=True).passed is True
    assert compile_text(CLEAN_PHENG_CONCEPT_PAPER, profile="academic", strict=True).passed is True
