"""Tests for v0.15.0 20-feature DepEd voice model and Philippine SHS bound thesis corpus."""

from __future__ import annotations

from pheng_compiler import analyze_voice_drift, compile_text
from pheng_compiler.parser import parse_document
from pheng_compiler.voice_model import FEATURE_NAMES, load_voice_weights


def test_voice_model_exposes_all_20_features_including_5_positive_deped_signals() -> None:
    assert len(FEATURE_NAMES) == 20
    weights = load_voice_weights()
    assert weights["model_version"] == "0.15.0"
    assert weights["train_human_count"] >= 20
    assert weights["train_llm_count"] >= 20
    assert weights["held_out_human_count"] >= 10
    for feat in (
        "lexical_reiteration_ratio",
        "mean_sv_clarity",
        "transition_role_diversity",
        "clause_structure_balance",
        "clean_enumeration_ratio",
    ):
        assert feat in weights["weights"]


def test_held_out_shs_bound_thesis_and_pshs_corpora_achieve_zero_false_positives() -> None:
    held_out_shs_texts = [
        (
            "academic",
            "This study aimed to determine the knowledge of Senior High School students of Sorsogon National "
            "High School in research writing. A descriptive survey research design was used to gather the needed "
            "data across Grade 12 sections. To determine the level of research knowledge, the researchers distributed "
            "a structured questionnaire to be answered by the respondents.",
        ),
        (
            "academic",
            "This study aims to describe the physical and chemical characteristics of the coastal habitat of "
            "Sipunculus species along selected intertidal zones in Western Visayas. Field measurements of substrate "
            "composition, salinity, and water temperature were recorded across three sampling stations. "
            "The results indicate consistent correlations between sediment grain size and specimen density.",
        ),
        (
            "academic",
            "This experimental study determined the effects of different concentrations of neem tree leaf extract "
            "on target agricultural pests under controlled laboratory conditions. Mortality rates were observed at "
            "regular intervals across four treatment groups and a control group. The findings suggest that higher "
            "extract concentrations produce measurable insecticidal activity after twenty-four hours.",
        ),
        (
            "academic",
            "This study examined the relationship between daily screen time and academic performance among "
            "Grade 12 STEM students in Metro Manila. Survey data on digital device usage were compared against "
            "quarterly general weighted averages across major subjects. The analysis showed a weak negative "
            "association between recreational screen hours and mathematics scores.",
        ),
    ]
    for prof, text in held_out_shs_texts:
        res = compile_text(text, profile=prof, strict=True)
        assert res.passed is True, f"False error on SHS thesis control: {res.diagnostics}"
        vd = res.stats["voice_drift"]
        assert vd["ai_voice_probability"] < 0.35
        assert vd["pheng_alignment"] >= 65


def test_voice_model_separates_authentic_shs_thesis_from_raw_llm_shs_slop() -> None:
    real_shs = (
        "This study aimed to assess the attainment of learning outcomes in Research among 272 Senior High School "
        "students across Practical Research 1, Practical Research 2, and Research Project. Data were gathered through "
        "a validated survey instrument and analyzed using weighted mean and standard deviation. Consequently, the "
        "researchers recommend structured mentoring sessions for statistical interpretation."
    )
    fake_llm_shs = (
        "In today's fast-paced digital age, Senior High School students navigate a multifaceted educational "
        "landscape, balancing academic demands while fostering holistic well-being. Rather than merely "
        "measuring grades, this transformative study delves into the intricate interplay of study habits, "
        "empowering educators to craft actionable interventions so learners can thrive effortlessly!"
    )
    rep_real = analyze_voice_drift(parse_document(real_shs))
    rep_fake = analyze_voice_drift(parse_document(fake_llm_shs))
    assert rep_real.ai_voice_probability < 0.35
    assert rep_fake.ai_voice_probability >= 0.72
    assert rep_real.pheng_alignment > rep_fake.pheng_alignment + 45
