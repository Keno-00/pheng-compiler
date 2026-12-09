"""Tests for v0.13.0 DepEd core data model, AST verbal/discourse primitives, TENSE001, and DISC003."""

from __future__ import annotations

from pheng_compiler import (
    DepEdPillar,
    DevelopmentPattern,
    JoosSpeechStyle,
    PhengCompiler,
    ProfileName,
    analyze_discourse,
    compile_text,
)
from pheng_compiler.parser import parse_document
from pheng_compiler.profiles import get_profile
from pheng_compiler.rules import ALL_RULES, build_default_registry


def test_all_registered_rules_declare_deped_pillar_competency_and_goal() -> None:
    registry = build_default_registry()
    assert len(ALL_RULES) >= 43
    for rule in registry.all_rules():
        meta = rule.metadata
        assert isinstance(meta.deped_pillar, DepEdPillar)
        assert meta.deped_competency.strip(), f"{meta.code} missing deped_competency"
        assert meta.deped_goal.strip(), f"{meta.code} missing deped_goal"
        d = meta.to_dict()
        assert d["deped_pillar"] == meta.deped_pillar.value
        assert d["deped_competency"] == meta.deped_competency
        assert d["deped_goal"] == meta.deped_goal

    for pillar in DepEdPillar:
        assert len(registry.by_pillar(pillar)) >= 4, f"Too few rules in {pillar.value}"


def test_profiles_map_to_joos_speech_styles_and_matatag_text_types() -> None:
    assert get_profile(ProfileName.GENERAL).joos_style == JoosSpeechStyle.CONSULTATIVE
    assert get_profile(ProfileName.FORMAL).joos_style == JoosSpeechStyle.FORMAL
    assert get_profile(ProfileName.TECHNICAL).joos_style == JoosSpeechStyle.CONSULTATIVE
    assert get_profile(ProfileName.ACADEMIC).joos_style == JoosSpeechStyle.FORMAL
    assert get_profile(ProfileName.ACADEMIC_INTL).joos_style == JoosSpeechStyle.FORMAL
    assert get_profile(ProfileName.TERSE).joos_style == JoosSpeechStyle.FROZEN
    for p in ProfileName:
        assert get_profile(p).matatag_text_type.strip()
    assert len(DevelopmentPattern) == 8


def test_score_breakdown_includes_by_deped_pillar_and_holistic_rubric() -> None:
    clean = (
        "DepEd English instruction teaches paragraph unity across every grade level. "
        "First, a clear topic sentence introduces one main idea. Additionally, supporting "
        "sentences carry key nouns forward across sentences. Consequently, Filipino readers "
        "follow technical and academic explanations without ambiguity."
    )
    res = compile_text(clean, profile="general", strict=True)
    assert res.passed is True
    assert set(res.score.by_deped_pillar.keys()) == {p.value for p in DepEdPillar}
    assert all(v == 100 for v in res.score.by_deped_pillar.values())
    assert res.score.holistic_rubric is not None
    assert res.score.holistic_rubric.overall >= 80
    payload = res.to_dict()
    assert "by_deped_pillar" in payload["score"]
    assert "holistic_rubric" in payload["score"]
    assert "DepEd Holistic Rubric" in res.to_human()


def test_compiler_and_list_rules_support_deped_pillar_filter() -> None:
    compiler = PhengCompiler()
    mech_rules = compiler.list_rules(pillar="mechanics")
    assert mech_rules
    assert all(r["deped_pillar"] == "mechanics" for r in mech_rules)
    org_rules = compiler.list_rules(pillar=DepEdPillar.ORGANIZATION)
    assert any(r["code"] == "DISC009" for r in org_rules)


def test_syntax_verbal_disambiguation_and_sentence_primitives() -> None:
    doc = parse_document(
        "Tracking session momentum prevents drift, and students review each draft to verify clarity."
    )
    s0 = doc.sentences[0]
    gerund_tok = next(t for t in s0.tokens if t.lower == "tracking")
    inf_tok = next(t for t in s0.tokens if t.lower == "verify")
    assert gerund_tok.is_finite is False
    assert inf_tok.is_finite is False
    assert s0.sentence_class == "compound"
    assert s0.opening_transition_role == "bare"
    assert s0.subject_verb_distance <= 4


def test_syntax_classifies_simple_complex_compound_complex_and_fragment() -> None:
    doc = parse_document(
        "The rubric guides revision. "
        "Because students need clarity, the rubric guides revision. "
        "Because students need clarity, the rubric guides revision, and teachers review each draft. "
        "Without any finite verb here."
    )
    classes = [s.sentence_class for s in doc.sentences]
    assert classes == ["simple", "complex", "compound_complex", "fragment"]


def test_tense001_allows_clean_present_tense_deped_exposition() -> None:
    present_expo = (
        "The parser scans Markdown blocks, masks inline code spans, and emits structured tokens "
        "for deterministic rule evaluation."
    )
    res = compile_text(present_expo, profile="technical", strict=True)
    assert res.passed is True
    assert not any(d.code == "TENSE001" for d in res.diagnostics)

    # Past-tense sequential event chains without aspectual anchoring still trigger TENSE001.
    past_flat = "The committee reviewed the records, approved the budget, and notified the offices."
    res_past = compile_text(past_flat, profile="formal")
    assert any(d.code == "TENSE001" for d in res_past.diagnostics)


def test_disc003_catches_back_to_back_duplicate_transitions_and_allows_bare_new_topic() -> None:
    dup_paras = (
        "The curriculum defines four properties of a well-written text across Senior High School.\n\n"
        "Additionally, Grade 8 modules teach transition signals for sequence and cause.\n\n"
        "Additionally, classroom rubrics evaluate paragraph unity and mechanics."
    )
    res_dup = compile_text(dup_paras, profile="formal")
    assert any(d.code == "DISC003" and "Duplicate back-to-back transition" in d.message for d in res_dup.diagnostics)

    bare_new_topic = (
        "The curriculum defines four properties of a well-written text across Senior High School.\n\n"
        "In addition, Grade 8 modules teach transition signals for sequence and cause.\n\n"
        "Classroom rubrics also evaluate paragraph unity and mechanical accuracy."
    )
    res_ok = compile_text(bare_new_topic, profile="formal", strict=True)
    assert not any(d.code == "DISC003" for d in res_ok.diagnostics)


def test_discourse_ast_computes_reiteration_unity_role_diversity_and_acronyms() -> None:
    text = (
        "The compiler defines six profiles for Philippine English prose. "
        "These six profiles match different communicative contexts. "
        "Moreover, explicit transitions signal logical shifts across paragraphs. "
        "Consequently, readers track each argument easily. "
        "However, the ZQXM module remains unintroduced here."
    )
    doc = parse_document(text)
    dp = analyze_discourse(doc)
    assert dp.lexical_reiteration_ratio > 0.0
    assert dp.mean_paragraph_unity >= 0.75
    assert dp.transition_role_diversity > 0.8
    assert any(acr == "ZQXM" for _, _, acr in dp.unintroduced_acronyms)


def test_discourse_ast_recognizes_introduced_acronym_and_universal_acronyms() -> None:
    text = (
        "The Department of Education (DepEd) updates the Reading and Writing Skills (RWS) guide. "
        "Under RWS, STEM and ABM learners practice paragraph unity using JSON and CSV datasets."
    )
    dp = analyze_discourse(parse_document(text))
    assert dp.unintroduced_acronyms == ()


def test_syntax_comma_splice_detection() -> None:
    splice_doc = parse_document("The survey closed on Friday, they submitted the scores immediately.")
    clean_doc = parse_document("The survey closed on Friday, and they submitted the scores immediately.")
    assert splice_doc.sentences[0].has_comma_splice is True
    assert clean_doc.sentences[0].has_comma_splice is False
