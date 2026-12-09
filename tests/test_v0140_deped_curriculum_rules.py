"""Tests for v0.14.0 DepEd curriculum rule expansion (ORG001, COH001, LANG001, MECH001-MECH005)."""

from __future__ import annotations

from pheng_compiler import DepEdPillar, compile_text
from pheng_compiler.rules import ALL_RULES


def test_total_rule_count_is_51_with_full_deped_coverage() -> None:
    assert len(ALL_RULES) == 51
    codes = {r.metadata.code for r in ALL_RULES}
    assert {"ORG001", "COH001", "LANG001", "MECH001", "MECH002", "MECH003", "MECH004", "MECH005"}.issubset(codes)


def test_org001_catches_closing_topic_drift_and_passes_unified_paragraph() -> None:
    drifted = (
        "Reading comprehension depends on explicit vocabulary instruction across Grade 4 classrooms. "
        "Teachers introduce unfamiliar terms before each guided reading lesson in small groups. "
        "Students practice identifying context clues across short informational passages every morning. "
        "Guided worksheets help learners connect new vocabulary items directly to main paragraph ideas. "
        "School canteen suppliers delivered fresh bread and bottled water to the east gate."
    )
    res_bad = compile_text(drifted, profile="general", strict=True)
    assert any(d.code == "ORG001" for d in res_bad.diagnostics)

    unified = (
        "Reading comprehension depends on explicit vocabulary instruction across Grade 4 classrooms. "
        "Teachers introduce unfamiliar terms before each guided reading lesson in small groups. "
        "Students practice identifying context clues across short informational passages every morning. "
        "Guided worksheets help learners connect new vocabulary items directly to main paragraph ideas. "
        "Consequently, consistent vocabulary instruction strengthens comprehension across subjects."
    )
    res_ok = compile_text(unified, profile="general", strict=True)
    assert not any(d.code == "ORG001" for d in res_ok.diagnostics)


def test_coh001_catches_unattended_demonstratives_without_duplicating_acad002() -> None:
    bad_general = "Scores rose in the third quarter. This improves overall placement across sections."
    res_gen = compile_text(bad_general, profile="formal", strict=True)
    assert any(d.code == "COH001" for d in res_gen.diagnostics)

    good_general = "Scores rose in the third quarter. This gain improves overall placement across sections."
    res_ok = compile_text(good_general, profile="formal", strict=True)
    assert not any(d.code == "COH001" for d in res_ok.diagnostics)

    # Academic unattended This/These must not emit duplicate COH001 + ACAD002 on the exact same span.
    acad_sample = "This shows that students benefited from structured outlines."
    res_acad = compile_text(acad_sample, profile="academic", strict=True)
    codes = [d.code for d in res_acad.diagnostics]
    assert "ACAD002" in codes
    assert "COH001" not in codes


def test_lang001_catches_unhedged_absolutes_outside_academic() -> None:
    bad = "Everyone knows that this workflow 100% guarantees zero errors."
    res = compile_text(bad, profile="general", strict=True)
    assert any(d.code == "LANG001" for d in res.diagnostics)

    good = "Classroom trials indicate that this workflow reduces common formatting errors."
    res_ok = compile_text(good, profile="general", strict=True)
    assert not any(d.code == "LANG001" for d in res_ok.diagnostics)


def test_mech001_catches_comma_splices_and_subordinator_fragments() -> None:
    splice = "The survey closed on Friday, they compiled all responses immediately."
    frag = "Because the validation server restarted unexpectedly."
    res_splice = compile_text(splice, profile="general")
    res_frag = compile_text(frag, profile="general")
    assert any(d.code == "MECH001" for d in res_splice.diagnostics)
    assert any(d.code == "MECH001" for d in res_frag.diagnostics)

    clean = (
        "The survey closed on Friday, and the coordinators compiled all responses immediately. "
        "Because the validation server restarted, the queued job finished cleanly."
    )
    res_ok = compile_text(clean, profile="general", strict=True)
    assert not any(d.code == "MECH001" for d in res_ok.diagnostics)


def test_mech002_catches_subject_verb_agreement_mismatches() -> None:
    bad = "These findings shows strong agreement, and each student have a printed rubric."
    res_bad = compile_text(bad, profile="formal")
    mech2 = [d for d in res_bad.diagnostics if d.code == "MECH002"]
    assert len(mech2) == 2

    good = "These findings show strong agreement, and each student has a printed rubric."
    res_ok = compile_text(good, profile="formal", strict=True)
    assert not any(d.code == "MECH002" for d in res_ok.diagnostics)


def test_mech003_catches_dangling_participles_and_buried_main_verbs() -> None:
    dangling = "Walking into the chemistry laboratory, the report showed higher test scores."
    res_d = compile_text(dangling, profile="academic", strict=True)
    assert any(d.code == "MECH003" for d in res_d.diagnostics)

    buried = (
        "The revised regional assessment rubric prepared by senior teachers across twelve public "
        "secondary divisions during the national summer training workshop improves student clarity."
    )
    res_b = compile_text(buried, profile="general", strict=True)
    assert any(d.code == "MECH003" for d in res_b.diagnostics)

    clean = (
        "After reviewing the chemistry laboratory logs, the researchers recorded higher test scores. "
        "The revised regional rubric improves student writing clarity across public schools."
    )
    res_ok = compile_text(clean, profile="academic", strict=True)
    assert not any(d.code == "MECH003" for d in res_ok.diagnostics)


def test_mech004_catches_faulty_parallelism_while_ai004_protects_clean_deped_parallel_lists() -> None:
    faulty = "The module teaches reading carefully, taking notes, and to summarize findings."
    res_bad = compile_text(faulty, profile="general", strict=True)
    assert any(d.code == "MECH004" for d in res_bad.diagnostics)

    clean_parallel = (
        "The module teaches reading carefully, taking notes, and summarizing findings. "
        "Teachers also review topic sentences, supporting details, and closing lines. "
        "Students revise drafts for organization, cohesion, and mechanics. "
        "Rubrics score clarity, grammar, and precision."
    )
    res_ok = compile_text(clean_parallel, profile="general", strict=True)
    assert not any(d.code in {"MECH004", "AI004"} for d in res_ok.diagnostics)


def test_mech005_flags_unintroduced_acronyms_but_allows_introduced_and_ph_acronyms() -> None:
    bad = "The ZQXM protocol governs regional classroom submissions."
    res_bad = compile_text(bad, profile="formal", strict=True)
    assert any(d.code == "MECH005" and d.matched_text == "ZQXM" for d in res_bad.diagnostics)

    good = (
        "The Zero-Queue Exchange Mechanism (ZQXM) governs regional classroom submissions. "
        "Under DepEd and CHED rules, STEM and ABM learners submit CSV logs by 5:00 PM PHT."
    )
    res_ok = compile_text(good, profile="formal", strict=True)
    assert not any(d.code == "MECH005" for d in res_ok.diagnostics)


def test_shs_practical_research_bound_thesis_prose_passes_academic_strict_zero_fp() -> None:
    shs_thesis_excerpt = (
        "This study aimed to determine the relationship between reading habits and paragraph coherence "
        "among Grade 11 Senior High School students in a public secondary school in Metro Manila. "
        "Using a descriptive-correlational research design, the researchers administered a validated "
        "survey questionnaire to 180 respondents across the STEM, ABM, and HUMSS strands.\n\n"
        "In addition, descriptive statistics and Pearson correlation were used to evaluate student "
        "responses and writing rubric scores. Findings revealed a moderate positive relationship between "
        "consistent reading frequency and paragraph unity across written outputs.\n\n"
        "Consequently, the researchers recommend that English teachers integrate explicit transition "
        "modeling and lexical reiteration exercises into Practical Research coursework."
    )
    res = compile_text(shs_thesis_excerpt, profile="academic", strict=True)
    assert res.passed is True, f"Unexpected diagnostics on SHS thesis prose: {res.diagnostics}"
    assert res.score.overall == 100
    assert res.score.by_deped_pillar[DepEdPillar.MECHANICS.value] == 100


def test_dogfooding_fixes_acronyms_complex_because_and_quoted_titles() -> None:
    """Verify mixed-case DepEd, fronted Because + main clause, and quoted titles never trigger false positives."""
    prose = (
        "The DepEd curriculum anchors **Standard/Educated PhEng** prose across Philippine schools. "
        "Because automated AI detectors often mistake legitimate cohesive framing for machine anomalies, "
        "contemporary NLP research confirms that those detectors disproportionately misclassify Outer Circle prose. "
        'Borlongan (2017) analyzed this convention in "Dissertation Acknowledgements in Philippine English."'
    )
    res = compile_text(prose, profile="technical", strict=True)
    assert not any(d.code in {"TENSE001", "TENSE002", "MECH001", "AI003"} for d in res.diagnostics), res.diagnostics

    # Genuine violations still trigger outside protective contexts.
    frag = compile_text("Because the server restarted.", profile="technical", strict=True)
    assert any(d.code == "MECH001" for d in frag.diagnostics)
    unquoted_uk = compile_text("Please review the Acknowledgements section carefully.", profile="technical", strict=True)
    assert any(d.code == "AI003" for d in unquoted_uk.diagnostics)
