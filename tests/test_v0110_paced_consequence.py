"""Tests for v0.11.0 Paced Cause-and-Effect upgrades, TENSE005 fix, and verified citations."""

from __future__ import annotations

from pheng_compiler import analyze_voice_drift, build_diagnostic_rejuicer, compile_text
from pheng_compiler.parser import parse_document
from pheng_compiler.rules import ALL_RULES
from pheng_compiler.voice_model import load_voice_weights
from test_redteam_gemini import CLEAN_PHENG_CONCEPT_PAPER


def test_disc006_catches_bare_clausal_purpose_so_and_guards_degree_and_idioms() -> None:
    bare_so = (
        "Under this architecture, peer-reviewed Philippine linguistic norms override automated "
        "heuristics so legitimate formal frame markers remain protected from false positives."
    )
    for prof in ("formal", "academic", "academic-intl"):
        res = compile_text(bare_so, profile=prof)
        assert any(d.code == "DISC006" for d in res.diagnostics), (
            f"Expected DISC006 bare clausal 'so' in {prof}, got {[d.code for d in res.diagnostics]}"
        )

    # DISC006 remains disabled in general and technical profiles.
    for prof in ("general", "technical"):
        res = compile_text(bare_so, profile=prof)
        assert not any(d.code == "DISC006" for d in res.diagnostics)

    # Guarded legitimate formal English uses of 'so' must produce zero false positives.
    clean_so_uses = (
        "So far, regional offices have submitted verified quarterly records. "
        "The baseline threshold is so clear that reviewers apply it consistently across cohorts. "
        "Doing so reduces audit delays across provincial departments. "
        "The committee also reviewed ten minutes or so of archived recordings so that the rubric remained calibrated."
    )
    for prof in ("formal", "academic", "academic-intl"):
        res = compile_text(clean_so_uses, profile=prof)
        assert not any(d.code == "DISC006" for d in res.diagnostics), (
            f"False positive DISC006 in {prof}: {[d.matched_text for d in res.diagnostics if d.code == 'DISC006']}"
        )


def test_disc008_catches_long_which_consequence_tail_and_rewards_paced_consequence_split() -> None:
    compressed = (
        "The validation pipeline inspects exact AST character offsets across Markdown paragraphs "
        "and excludes fenced code blocks before rule execution, which allows academic writers "
        "to verify every rule against source references reliably. "
        "Furthermore, the compiler separates local Philippine conventions from international copyediting "
        "rules through explicit profile definitions, which ensures that institutional documents maintain "
        "register consistency across publication venues."
    )
    res_compressed = compile_text(compressed, profile="academic-intl", strict=True)
    disc008_hits = [d for d in res_compressed.diagnostics if d.code == "DISC008"]
    assert len(disc008_hits) >= 2

    # Short or non-consequence ', which' clauses must not trigger DISC008.
    clean_which = (
        "The dataset, which contains four hundred institutional excerpts, covers four Philippine regions. "
        "The compiler logs offsets, which helps."
    )
    res_clean_which = compile_text(clean_which, profile="academic-intl")
    assert not any(d.code == "DISC008" for d in res_clean_which.diagnostics)

    # Breaking compressed tails into paced explicit consequence sentences passes 100/100 and lowers p_ai.
    paced = (
        "The validation pipeline inspects exact AST character offsets across Markdown paragraphs "
        "and excludes fenced code blocks prior to rule execution. Consequently, academic writers "
        "verify each diagnostic directly against source references. "
        "Furthermore, the compiler separates local Philippine conventions from international copyediting "
        "rules through explicit profile definitions. Thus, institutional documents maintain register "
        "consistency across publication venues."
    )
    res_paced = compile_text(paced, profile="academic-intl", strict=True)
    assert res_paced.passed is True
    assert res_paced.score.overall == 100

    drift_compressed = analyze_voice_drift(parse_document(compressed))
    drift_paced = analyze_voice_drift(parse_document(paced))
    assert drift_paced.ai_voice_probability < drift_compressed.ai_voice_probability
    assert drift_paced.pheng_alignment > drift_compressed.pheng_alignment


def test_tense005_does_not_false_positive_on_fronted_signpost_plus_because() -> None:
    fronted_signpost = (
        "However, because the compiler prioritizes peer-reviewed Philippine linguistic norms over "
        "generic AI-slop heuristics, legitimate formal frame markers remain valid across institutional drafts. "
        "In addition, although earlier pipelines relied on flat phrase blacklists, structured AST spans "
        "isolate prose clauses cleanly inside Markdown documents."
    )
    for prof in ("general", "formal", "academic", "academic-intl"):
        res = compile_text(fronted_signpost, profile=prof)
        assert not any(d.code == "TENSE005" for d in res.diagnostics), (
            f"Unexpected TENSE005 false positive in {prof}: {[d.message for d in res.diagnostics]}"
        )

    # Genuine trailing buried causal anchor on a long sentence must still fire TENSE005.
    buried = (
        "The review committee postponed the departmental compliance audit across all regional offices "
        "and suspended final clearance issuance because the supporting financial schedules were incomplete."
    )
    res_buried = compile_text(buried, profile="academic")
    assert any(d.code == "TENSE005" for d in res_buried.diagnostics)


def test_rejuicer_emits_paced_consequence_rewrite_scope_and_anti_shortcuts() -> None:
    bare_so_res = compile_text(
        "The secretariat enforces profile boundaries so regional offices retain consistent formatting.",
        profile="formal",
    )
    rejuicer = build_diagnostic_rejuicer("formal", bare_so_res.diagnostics)
    assert rejuicer["rewrite_scope"] == "rewrite_sentence"
    assert any("Consequently," in s for s in rejuicer["anti_shortcuts"])
    assert any("Consequently," in t for t in rejuicer["targeted_tips"])


def test_all_rule_citations_use_verified_markey_2024_and_zero_placeholder_2026() -> None:
    by_code = {rule.metadata.code: rule.metadata for rule in ALL_RULES}
    for code, meta in by_code.items():
        for cit in meta.citations:
            assert "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026)" not in cit, (
                f"Outdated placeholder citation left in {code}: {cit}"
            )

    for code in ("AI002", "AI004", "AI005", "AI007", "DISC005", "DISC007", "DISC008"):
        assert any("Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024)" in c for c in by_code[code].citations), (
            f"Missing verified Markey et al. (2024) citation on {code}"
        )

    for code in ("DISC006", "DISC008", "AI007"):
        assert any("Hyland, K. (2005)" in c for c in by_code[code].citations), (
            f"Missing Hyland (2005) metadiscourse citation on {code}"
        )


def test_v0110_voice_model_version_and_held_out_zero_false_positives() -> None:
    weights = load_voice_weights()
    ver = tuple(int(x) for x in weights["model_version"].split("."))
    assert ver >= (0, 11, 0)

    external_human_controls = (
        (
            "academic-intl",
            "The Philippine component of the International Corpus of English has been completed, "
            "and is now available in two CD-ROMs. This paper presents an overview of the Philippine "
            "component, one of 20 country or regional corpora under the ICE.",
        ),
        (
            "general",
            "Mass promotions of students and lowering of grading standards are being abolished. "
            "The best teachers are being assigned to Grades 1 to 3 in the public school system. "
            "According to Department of Education Secretary Sonny Angara, these are among the moves "
            "being undertaken by DepEd to address the large number of struggling readers particularly in Grades 1 to 3.",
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
    )

    for prof, text in external_human_controls:
        res = compile_text(text, profile=prof)
        flagged = [d.code for d in res.diagnostics if d.code in {"DISC006", "DISC008", "AI007"}]
        assert not flagged, f"False positive {flagged} on held-out human prose ({prof})"
