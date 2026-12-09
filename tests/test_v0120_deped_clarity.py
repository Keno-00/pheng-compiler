"""Tests for v0.12.0 DepEd Philippine English foundation, DISC009, ACAD004 epistemic suggest, and syntax fixes."""

from __future__ import annotations

from pheng_compiler import (
    ProfileName,
    analyze_voice_drift,
    build_diagnostic_rejuicer,
    compile_text,
    get_register_brief,
)
from pheng_compiler.parser import parse_document
from pheng_compiler.voice_model import load_voice_weights


def test_disc009_catches_parenthetical_cargo_dump_and_passes_lexical_reiteration() -> None:
    compressed = (
        "To govern register variation, the compiler defines six profiles "
        "(general, formal, technical, terse, academic, and academic-intl)."
    )
    for prof in ("general", "formal", "technical", "academic", "academic-intl"):
        res = compile_text(compressed, profile=prof)
        assert any(d.code == "DISC009" for d in res.diagnostics), (
            f"Expected DISC009 parenthetical cargo-dump in {prof}, got {[d.code for d in res.diagnostics]}"
        )

    # Academic parenthetical citations must never false-trigger DISC009.
    cited = (
        "Educated Filipino scholars follow explicit transitions across paragraph boundaries "
        "(Bautista, Lising, & Dayag, 2004; Mojica, 2005; Gamad et al., 2024; Borlongan, 2022)."
    )
    res_cited = compile_text(cited, profile="academic-intl", strict=True)
    assert not any(d.code == "DISC009" for d in res_cited.diagnostics)

    # DepEd unpacked lexical reiteration passes 100/100 cleanly.
    unpacked = (
        "To govern register variation, the compiler defines six profiles. "
        "The six profiles are general, formal, technical, terse, academic, and academic-intl."
    )
    res_unpacked = compile_text(unpacked, profile="academic-intl", strict=True)
    assert res_unpacked.passed is True
    assert res_unpacked.score.overall == 100


def test_disc009_catches_stacked_hyphenated_modifiers_and_allows_normal_stem_terms() -> None:
    stacked = (
        "This study presents a zero-dependency corpus-calibrated diagnostic-aware prose compiler "
        "for university manuscripts."
    )
    res_stacked = compile_text(stacked, profile="academic-intl")
    assert any(d.code == "DISC009" for d in res_stacked.diagnostics)

    spread_compressed = (
        "The Markdown-aware engine links a corpus-calibrated score with a diagnostic-aware brief "
        "for Philippine academic drafts."
    )
    res_spread = compile_text(spread_compressed, profile="general")
    assert any(d.code == "DISC009" for d in res_spread.diagnostics)

    # Normal lexicalized or STEM technical compounds must produce zero false positives.
    stem_clean = (
        "The model compares multi-level qudits against two-level qubits across real-time "
        "and long-term benchmarks to evaluate practical trade-offs."
    )
    res_stem = compile_text(stem_clean, profile="academic-intl", strict=True)
    assert not any(d.code == "DISC009" for d in res_stem.diagnostics)


def test_disc009_catches_overloaded_enumeration_tail() -> None:
    overloaded = (
        "The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD, "
        "and every rule in the registry must declare a published scholarly source."
    )
    for prof in ("general", "formal", "academic", "academic-intl"):
        res = compile_text(overloaded, profile=prof)
        assert any(d.code == "DISC009" for d in res.diagnostics), (
            f"Expected DISC009 overloaded enumeration tail in {prof}"
        )

    clean_split = (
        "The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD. "
        "Every rule in the registry must declare a published scholarly source."
    )
    res_clean = compile_text(clean_split, profile="academic-intl", strict=True)
    assert res_clean.passed is True
    assert res_clean.score.overall == 100


def test_acad004_distinguishes_epistemic_suggest_from_mandative_suggest() -> None:
    epistemic = (
        "These empirical outcomes suggest that syntactic verification offers a reliable alternative "
        "to opaque AI detectors. Similarly, the survey findings strongly suggest that explicit "
        "transitions improves readability."
    )
    # Only checking the first sentence cleanly without grammar slip on second:
    epistemic_clean = (
        "These empirical outcomes suggest that syntactic verification offers a reliable alternative "
        "to opaque AI detectors. Similarly, the survey findings strongly suggest that explicit "
        "instruction improves student writing clarity."
    )
    res_epistemic = compile_text(epistemic_clean, profile="academic-intl", strict=True)
    assert not any(d.code == "ACAD004" for d in res_epistemic.diagnostics), (
        f"False positive ACAD004 on epistemic suggest: {res_epistemic.diagnostics}"
    )

    # Human/institutional mandative suggest must still trigger ACAD004.
    mandative_bad = "The committee suggested that the department adopts the updated checklist."
    res_mand = compile_text(mandative_bad, profile="academic-intl")
    assert any(d.code == "ACAD004" for d in res_mand.diagnostics)


def test_syntax_does_not_mistag_educated_adjective_or_transitions_plural_noun() -> None:
    sent = (
        "Educated Filipino scholars follow American-aligned orthography, calibrated epistemic hedging, "
        "and explicit interactive transitions across paragraph boundaries."
    )
    doc = parse_document(sent)
    chains = [vc.text.lower() for vc in doc.sentences[0].verb_chains]
    assert "educated" not in chains
    assert "transitions" not in chains
    assert "follow" in chains

    res = compile_text(sent, profile="academic-intl", strict=True)
    assert not any(d.code == "TENSE001" for d in res.diagnostics)


def test_deped_curriculum_embedded_across_all_six_profiles_and_rejuicer() -> None:
    for profile in ProfileName:
        brief = get_register_brief(profile)
        assert any("Department of Education (DepEd)" in cit for cit in brief.research_anchors), (
            f"Missing DepEd curriculum anchor in {profile.value} brief"
        )
        assert any("DepEd" in p for p in brief.voice_principles), (
            f"Missing DepEd clarity principle in {profile.value} brief"
        )

    res = compile_text(
        "The compiler defines six profiles (general, formal, technical, terse, academic, and academic-intl).",
        profile="general",
    )
    rejuicer = build_diagnostic_rejuicer("general", res.diagnostics)
    assert rejuicer["rewrite_scope"] == "rewrite_sentence"
    assert any("The six profiles are" in s for s in rejuicer["anti_shortcuts"])


def test_v0120_voice_model_penalizes_nominal_compression_and_rewards_deped_clarity() -> None:
    weights = load_voice_weights()
    assert tuple(int(p) for p in weights["model_version"].split(".")) >= (0, 12, 0)
    assert weights["weights"]["nominal_compression_per_100"] > 0.15

    heavy_compressed = (
        "This study presents a zero-dependency citation-backed Markdown-aware prose compiler combining "
        "a corpus-calibrated statistical voice model with a diagnostic-aware rejuicer across six profiles "
        "(general, formal, technical, terse, academic, and academic-intl). However, instruction-tuned models "
        "generate RLHF-overrepresented stance adjectives and Goodhart-style patches across seven families "
        "(AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD)."
    )
    unpacked_deped = (
        "This study presents a deterministic prose compiler that enforces 43 rules backed by linguistic "
        "citations. To govern register variation, the compiler defines six profiles. The six profiles are "
        "general, formal, technical, terse, academic, and academic-intl. Furthermore, the system pairs "
        "a Markdown parser with a statistical voice model. Consequently, formal Philippine English "
        "markers remain protected from false positives. Additionally, the compiler requires no external "
        "runtime packages."
    )
    d_heavy = analyze_voice_drift(parse_document(heavy_compressed))
    d_unpacked = analyze_voice_drift(parse_document(unpacked_deped))
    assert d_unpacked.ai_voice_probability < d_heavy.ai_voice_probability
    assert d_unpacked.pheng_alignment > d_heavy.pheng_alignment
    assert d_unpacked.features["nominal_compression_per_100"] == 0.0
