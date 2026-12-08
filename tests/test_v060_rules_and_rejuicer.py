"""Comprehensive v0.6.0 tests for the 11 new PhEng rules, 8 rule/syntax refinements, and upgraded rejuicer."""

from __future__ import annotations

import json

from pheng_compiler import ProfileName, build_diagnostic_rejuicer, compile_text, get_register_brief
from pheng_compiler.cli import main as cli_main


def test_disc006_colloquial_resultative_so_vs_purpose_and_profiles() -> None:
    sample = "The data were incomplete, so the panel postponed the review. So, the team rescheduled."
    formal_res = compile_text(sample, profile="formal", strict=True)
    assert any(d.code == "DISC006" for d in formal_res.diagnostics)

    acad_res = compile_text(sample, profile="academic", strict=True)
    assert any(d.code == "DISC006" for d in acad_res.diagnostics)

    # Disabled in general and technical profiles.
    gen_res = compile_text(sample, profile="general", strict=True)
    assert not any(d.code == "DISC006" for d in gen_res.diagnostics)

    # Purpose 'so that' and phrase 'So far,' must not trigger DISC006.
    clean = "So far, we prepared the files, so that reviewers can verify each entry."
    clean_res = compile_text(clean, profile="formal", strict=True)
    assert not any(d.code == "DISC006" for d in clean_res.diagnostics)


def test_lex005_mass_nouns_and_local_vs_intl_researches_split() -> None:
    core = compile_text("The laboratory bought new equipments and gathered feedbacks.", profile="general")
    assert any(d.code == "LEX005" for d in core.diagnostics)

    # Local PhEng 'researches'/'trainings' pass academic and emit advisory ACAD005 warning in non-strict academic-intl.
    local_acad = compile_text(
        "Prior researches and regional trainings support this curriculum framework.",
        profile="academic",
        strict=True,
    )
    assert not any(d.code in {"LEX005", "ACAD005"} for d in local_acad.diagnostics)

    intl_non_strict = compile_text(
        "Prior researches and regional trainings support this curriculum framework.",
        profile="academic-intl",
        strict=False,
    )
    assert intl_non_strict.passed is True
    assert any(d.code == "ACAD005" for d in intl_non_strict.diagnostics)

    intl_strict = compile_text(
        "Prior researches and regional trainings support this curriculum framework.",
        profile="academic-intl",
        strict=True,
    )
    assert intl_strict.passed is False
    assert any(d.code == "ACAD005" for d in intl_strict.diagnostics)


def test_lex006_prepositions_and_noun_guards() -> None:
    bad = "We will request for documents and discuss about issues that result to delays."
    res = compile_text(bad, profile="formal", strict=True)
    lex6 = [d for d in res.diagnostics if d.code == "LEX006"]
    assert len(lex6) >= 3

    # Noun phrases 'a request for' and 'puts stress on' must NOT false-positive.
    good = "The office filed a request for clarification because peak traffic puts stress on routers."
    good_res = compile_text(good, profile="formal", strict=True)
    assert not any(d.code == "LEX006" for d in good_res.diagnostics)

    # Official Philippine '.gov.ph' 'in behalf of' is honored in formal and advisory-warned in academic-intl.
    behalf_formal = compile_text("We write in behalf of the regional secretariat.", profile="formal", strict=True)
    assert not any(d.code == "LEX006" for d in behalf_formal.diagnostics)

    behalf_intl = compile_text("We write in behalf of the regional secretariat.", profile="academic-intl", strict=False)
    assert behalf_intl.passed is True
    assert any(d.code == "ACAD005" for d in behalf_intl.diagnostics)


def test_lex007_double_marked_morphology() -> None:
    bad = "The request was taken cared of, though the clerk did not went to the counter and should had waited."
    res = compile_text(bad, profile="general")
    lex7 = [d for d in res.diagnostics if d.code == "LEX007"]
    assert len(lex7) == 3

    pledged = compile_text("She is now a full-pledged engineer.", profile="general")
    assert any(d.code == "LEX007" for d in pledged.diagnostics)


def test_lex008_missing_transitive_complements() -> None:
    bad = "We assure that applicants can avail the promo, which enables to save costs when they cannot afford."
    res = compile_text(bad, profile="formal")
    lex8 = [d for d in res.diagnostics if d.code == "LEX008"]
    assert len(lex8) == 4

    good = "We assure you that applicants can avail of the promo, which enables teams to reduce costs."
    good_res = compile_text(good, profile="formal", strict=True)
    assert not any(d.code == "LEX008" for d in good_res.diagnostics)


def test_lex009_partitive_one_of_the_and_majority_of_split() -> None:
    bad = compile_text("This gap is one of the main reason behind the delay.", profile="formal")
    assert any(d.code == "LEX009" for d in bad.diagnostics)

    # Compound noun 'one of the system components' must not false-positive.
    compound = compile_text("The parser is one of the system components under review.", profile="formal", strict=True)
    assert not any(d.code == "LEX009" for d in compound.diagnostics)

    # Zero-article 'Majority of' is honored in academic, and emits advisory ACAD003 warning in academic-intl.
    maj_local = compile_text("Majority of the respondents reported consistent gains.", profile="academic", strict=True)
    assert not any(d.code in {"LEX009", "ACAD003"} for d in maj_local.diagnostics)

    maj_intl = compile_text("Majority of the respondents reported consistent gains.", profile="academic-intl", strict=False)
    assert maj_intl.passed is True
    assert any(d.code == "ACAD003" for d in maj_intl.diagnostics)


def test_prag004_plural_closings_and_prag005_pleonasms() -> None:
    memo_us = (
        "Pursuant to the quarterly audit schedule closing at 5:00 PM PHT (UTC+8), the secretariat has already "
        "posted the revised forms for your reference.\n\n"
        "In addition, regional coordinators are currently validating all uploaded attachments so that review "
        "panels can complete validation promptly.\n\n"
        "Please let us know if your unit requires any further clarification regarding the schedule."
    )
    res_memo = compile_text(memo_us, profile="formal", strict=True)
    assert res_memo.passed is True
    assert not any(d.code == "PRAG004" for d in res_memo.diagnostics)

    pleonasm = compile_text("Kindly please review the memo herewith as per the notice.", profile="formal")
    assert len([d for d in pleonasm.diagnostics if d.code == "PRAG005"]) >= 3

    # Official Philippine institutional formulas ('for your perusal', 'Please be guided accordingly') pass formal cleanly.
    gov_memo = (
        "Pursuant to Memorandum Circular No. 12 closing at 5:00 PM PHT (UTC+8), the revised guidelines "
        "are attached for your perusal.\n\n"
        "In addition, regional directors should verify compliance rosters prior to Friday noon.\n\n"
        "Please be guided accordingly."
    )
    res_gov = compile_text(gov_memo, profile="formal", strict=True)
    assert res_gov.passed is True
    assert res_gov.diagnostics == ()


def test_tense006_present_perfect_past_anchor_and_unanchored_had() -> None:
    bad_pp = compile_text("The committee has submitted the report yesterday.", profile="formal")
    assert any(d.code == "TENSE006" for d in bad_pp.diagnostics)

    # 'since 2020' is valid present perfect and must NOT flag.
    good_since = compile_text("The office has maintained this archive since 2020.", profile="formal", strict=True)
    assert not any(d.code == "TENSE006" for d in good_since.diagnostics)

    # Standalone unanchored pluperfect.
    bad_had = compile_text("The team had conducted a baseline survey.", profile="academic")
    assert any(d.code == "TENSE006" for d in bad_had.diagnostics)

    # Properly anchored pluperfect must NOT flag.
    good_had = compile_text(
        "Before the audit started, the team had already conducted a baseline survey.",
        profile="academic",
        strict=True,
    )
    assert not any(d.code == "TENSE006" for d in good_had.diagnostics)


def test_tense007_unconditioned_would_vs_polite_and_conditional_would() -> None:
    bad = compile_text("This study would examine how the system would compute scores.", profile="academic")
    assert len([d for d in bad.diagnostics if d.code == "TENSE007"]) == 2

    polite = compile_text("We would appreciate your timely endorsement of the memo.", profile="formal", strict=True)
    assert not any(d.code == "TENSE007" for d in polite.diagnostics)

    cond = compile_text("If the cache expires, the system would compute fresh scores.", profile="technical", strict=True)
    assert not any(d.code == "TENSE007" for d in cond.diagnostics)


def test_tense008_enclitic_transfer_and_tense004_double_connectors() -> None:
    enc = compile_text(
        "Even he was tired, he only had two hours only and the report is finish already.",
        profile="general",
    )
    assert len([d for d in enc.diagnostics if d.code == "TENSE008"]) >= 3

    clean_even = compile_text("Even though he was tired, he finished the draft on time.", profile="general", strict=True)
    assert not any(d.code == "TENSE008" for d in clean_even.diagnostics)

    dbl = compile_text(
        "Although the logs were incomplete, but the team can able to finish. Because it rained, so we stayed.",
        profile="general",
    )
    assert len([d for d in dbl.diagnostics if d.code == "TENSE004"]) >= 3


def test_tense003_expanded_evidentials_and_formal_hearsay() -> None:
    bad = compile_text("They say that the schedule probably might move as per rumors.", profile="formal")
    assert len([d for d in bad.diagnostics if d.code == "TENSE003"]) >= 3


def test_acad002_full_gustilo_hyland_informality_and_acad004_adjectival_mandatives() -> None:
    inf = compile_text(
        "And you can observe this trend across schools, etc.\n\n"
        "This shows why readers ask: why did scores drop?",
        profile="academic",
    )
    acad2 = [d for d in inf.diagnostics if d.code == "ACAD002"]
    assert len(acad2) >= 5

    # Adjectival, nominal, and negative indicative mandatives.
    adj_mand = compile_text(
        "It is essential that the office should revise the rubric. "
        "The requirement that each unit submits logs applies broadly. "
        "The panel recommended that the office does not delay approval.",
        profile="academic",
    )
    acad4 = [d for d in adj_mand.diagnostics if d.code == "ACAD004"]
    assert len(acad4) == 3

    # Proper bare subjunctive passes cleanly.
    good_mand = compile_text(
        "It is essential that the office revise the rubric and that the unit not delay approval.",
        profile="academic",
        strict=True,
    )
    assert not any(d.code == "ACAD004" for d in good_mand.diagnostics)


def test_acad005_localized_false_friends_scoped_to_academic_intl() -> None:
    sample = "Participants taking up masteral degrees filled up a questionnaire based from prior batches."
    local = compile_text(sample, profile="academic", strict=True)
    assert not any(d.code == "ACAD005" for d in local.diagnostics)

    intl = compile_text(sample, profile="academic-intl", strict=True)
    assert len([d for d in intl.diagnostics if d.code == "ACAD005"]) >= 3

    salvage = compile_text("The team tried to salvage the damaged archive.", profile="academic-intl")
    assert any(d.code == "ACAD005" for d in salvage.diagnostics)


def test_lex002_case_insensitivity_imperial_units_and_per_sentence_pht() -> None:
    res = compile_text(
        "The briefing starts at 9:00 AM PHT (UTC+8). "
        "However, the secondary call begins at 5 PM EST when temperatures hit 85°F and winds reach 40 mph.",
        profile="formal",
    )
    lex2 = [d for d in res.diagnostics if d.code == "LEX002"]
    assert len(lex2) == 3


def test_pur001_acronym_guards_and_new_particles() -> None:
    clean = compile_text(
        "She completed her BA in Linguistics and sent the form to PO Box 412 despite a loud din outside.",
        profile="academic",
        strict=True,
    )
    assert not any(d.code == "PUR001" for d in clean.diagnostics)

    bad = compile_text("Wait nga, di ba we checked the records din po?", profile="general")
    assert len([d for d in bad.diagnostics if d.code == "PUR001"]) >= 4


def test_syntax_participial_adjective_and_plural_noun_homograph_guards() -> None:
    from pheng_compiler.parser import parse_document

    prose = (
        "Consequently, its formal register favors brisk administrative economy to mark completed states "
        "and honor documented Philippine thesis norms without stacked rule-of-three padding."
    )
    doc = parse_document(prose)
    tok_map = {t.lower: t.pos_hint for t in doc.sentences[0].tokens}
    assert tok_map["completed"] == "ADJ"
    assert tok_map["documented"] == "ADJ"
    assert tok_map["stacked"] == "ADJ"
    assert tok_map["states"] == "OTHER"

    res = compile_text(prose, profile="general", strict=True)
    assert not any(d.code in {"TENSE001", "TENSE002"} for d in res.diagnostics)


def test_ai002_em_dash_verb_contrast_and_ai003_expanded_british_spellings() -> None:
    res = compile_text(
        "This parser isn't just fast—at its core, it unlocks clarity. "
        "We should emphasise and summarise movement towards grey licences.",
        profile="general",
    )
    codes = {d.code for d in res.diagnostics}
    assert {"AI002", "AI003"}.issubset(codes)


def test_voice_rejuicer_quality_diversity_and_cli_parity(tmp_path, capsys) -> None:
    # No repetitive "Because..." opening across profiles.
    because_openers = [
        p.value
        for p in ProfileName
        if get_register_brief(p).exemplar_good.lstrip().startswith("Because ")
    ]
    assert len(because_openers) == 0

    # Formal exemplar is 3 paragraphs and passes PRAG004 + DISC003 strictly.
    formal_brief = get_register_brief("formal")
    formal_res = compile_text(formal_brief.exemplar_good, profile="formal", strict=True)
    assert formal_res.passed is True
    assert formal_res.stats["paragraphs"] >= 3
    assert formal_res.score.overall == 100

    # Formal exemplar_bad now catches LEX002 ('5 PM EST'); technical exemplar_bad catches AI002.
    formal_bad = compile_text(formal_brief.exemplar_bad, profile="formal", strict=True)
    assert any(d.code == "LEX002" for d in formal_bad.diagnostics)

    tech_bad = compile_text(get_register_brief("technical").exemplar_bad, profile="technical", strict=True)
    assert any(d.code == "AI002" for d in tech_bad.diagnostics)

    # Diagnostic-aware rejuicer emits rewrite_scope, targeted_tips, and anti_shortcuts.
    rejuicer = build_diagnostic_rejuicer("formal", formal_bad.diagnostics)
    assert rejuicer["targeted_tips"]
    assert rejuicer["rewrite_scope"] in {"local_edit", "rewrite_sentence", "rewrite_paragraph"}

    # Surface-only fix -> local_edit; hype metaphor -> rewrite_sentence + anti_shortcuts; structural slop -> rewrite_paragraph.
    local_res = compile_text("Please check the colour palette.", profile="general")
    assert build_diagnostic_rejuicer("general", local_res.diagnostics)["rewrite_scope"] == "local_edit"

    hype_res = compile_text("Can this architecture actually earn its keep?", profile="general")
    hype_rej = build_diagnostic_rejuicer("general", hype_res.diagnostics)
    assert hype_rej["rewrite_scope"] == "rewrite_sentence"
    assert any("Mad-Libs" in s for s in hype_rej["anti_shortcuts"])

    flat_res = compile_text("The check ran cleanly. It updated the log. The report is ready.", profile="general")
    flat_rej = build_diagnostic_rejuicer("general", flat_res.diagnostics)
    assert flat_rej["rewrite_scope"] == "rewrite_paragraph"
    assert flat_rej["anti_shortcuts"]

    # Phantom-foil and warm-up filler checks in AI001 / AI002.
    foil_res = compile_text(
        "When it comes to compilers, many people assume speed matters most. "
        "Far from being merely a linter, it works rather than simply flagging typos.",
        profile="general",
    )
    foil_codes = {d.code for d in foil_res.diagnostics}
    assert {"AI001", "AI002"}.issubset(foil_codes)

    # CLI emits voice_rejuicer even on non-strict warnings.
    warn_file = tmp_path / "warn.md"
    warn_file.write_text("Obviously, you failed to check the logs.", encoding="utf-8")
    rc = cli_main(["check", str(warn_file), "--format", "json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert "voice_rejuicer" in payload
    assert payload["voice_rejuicer"]["targeted_tips"]
    assert payload["voice_rejuicer"]["rewrite_scope"] == "local_edit"
