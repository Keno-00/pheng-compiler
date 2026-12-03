"""Adversarial edge-case tests closing real LLM slip-ups and false positives."""

import pytest

from pheng_compiler.compiler import compile_text
from pheng_compiler.parser import parse_document


def test_curly_apostrophes_cannot_bypass_ai_or_prag_rules() -> None:
    draft = "Without further ado, let’s dive in—it’s important we don’t miss today’s fast-paced world."
    res = compile_text(draft, profile="formal", strict=True)
    codes = {d.code for d in res.diagnostics}
    assert "AI001" in codes
    assert "PRAG003" in codes


@pytest.mark.parametrize(
    "sample",
    [
        "The missing piece is not another word list—it is inter-sentence cohesion.",
        "This is not a bug. It is a feature.",
        "The framework isn’t about speed; it’s about clarity.",
        "Pheng does not merely lint words—it guides full discourse structure.",
        "This update is less about formatting and more about clarity.",
    ],
)
def test_ai002_catches_all_negative_parallelism_variants_as_error(sample: str) -> None:
    res = compile_text(sample, profile="general", strict=False)
    assert res.passed is False
    assert res.exit_code == 1
    assert any(d.code == "AI002" for d in res.diagnostics)


def test_ai003_allows_plural_noun_analyses_but_flags_verb_analyses() -> None:
    noun_ok = "Recent corpus analyses demonstrate consistent patterns across regions."
    res_ok = compile_text(noun_ok, profile="academic", strict=True)
    assert not any(d.code == "AI003" for d in res_ok.diagnostics)

    verb_bad = "This study analyses three hundred essays from Manila universities."
    res_bad = compile_text(verb_bad, profile="academic", strict=True)
    assert any(d.code == "AI003" for d in res_bad.diagnostics)


def test_acad004_catches_indicative_s_and_is_while_allowing_plural_nouns_and_subjunctive() -> None:
    bad_s = "The panel recommended that each student submits the revised thesis draft."
    res_s = compile_text(bad_s, profile="academic-intl", strict=True)
    assert res_s.passed is False
    assert any(d.code == "ACAD004" for d in res_s.diagnostics)

    bad_is = "The committee proposed that the system is reviewed prior to deployment."
    res_is = compile_text(bad_is, profile="academic-intl", strict=True)
    assert res_is.passed is False
    assert any(d.code == "ACAD004" for d in res_is.diagnostics)

    good_subj = "The panel recommended that each student submit the revised thesis draft."
    res_good = compile_text(good_subj, profile="academic-intl", strict=True)
    assert res_good.passed is True

    plural_noun_ok = "The findings suggested that the results indicate steady progress."
    res_plural = compile_text(plural_noun_ok, profile="academic-intl", strict=True)
    assert not any(d.code == "ACAD004" for d in res_plural.diagnostics)


def test_acad001_catches_sweeping_absolutist_claims_in_academic_intl() -> None:
    bad = "The experiment proves that feedback improves all student writing without exception."
    res = compile_text(bad, profile="academic-intl", strict=False)
    assert res.passed is False
    assert any(d.code == "ACAD001" for d in res.diagnostics)


def test_disc005_catches_codex_clipped_flatness_and_skips_terse_or_connected_prose() -> None:
    clipped = (
        "The revised draft passed with zero errors. "
        "Pheng pointed out the wording. "
        "I chose how to revise it."
    )
    res_gen = compile_text(clipped, profile="general", strict=True)
    assert res_gen.passed is False
    assert any(d.code == "DISC005" for d in res_gen.diagnostics)

    res_terse = compile_text(clipped, profile="terse", strict=True)
    assert res_terse.passed is True

    connected = (
        "Because the revised draft passed with zero errors, Pheng highlighted the remaining "
        "wording choices clearly; consequently, I adjusted the opening sentence."
    )
    res_conn = compile_text(connected, profile="general", strict=True)
    assert not any(d.code == "DISC005" for d in res_conn.diagnostics)


def test_markdown_table_rows_without_periods_parse_separately() -> None:
    table = (
        "| Family | Rules | Focus |\n"
        "| --- | --- | --- |\n"
        "| `AI` | `AI001` | Anti-AI clichés |\n"
        "| `PUR` | `PUR001` | Pure-English guard |\n"
        "| `TENSE` | `TENSE001` | Aspectual anchoring |\n"
    )
    doc = parse_document(table)
    row_blocks = [b for b in doc.blocks if b.kind == "table_row"]
    assert len(row_blocks) == 4
    res = compile_text(table, profile="technical", strict=True)
    assert res.passed is True


def test_tense005_respects_fronted_context_inside_bold_labeled_list_item() -> None:
    item = (
        "- **Clause Handling**: Because the regional office requires complete verification "
        "prior to Friday's cut-off, please attach every supporting sheet with your endorsement."
    )
    res = compile_text(item, profile="general", strict=True)
    assert not any(d.code == "TENSE005" for d in res.diagnostics)


def test_prag003_catches_positive_and_curly_contractions_in_formal_and_academic() -> None:
    text = "It’s clear that we’re unable to finish because they’ve delayed approval."
    res = compile_text(text, profile="academic", strict=True)
    prag3 = [d for d in res.diagnostics if d.code == "PRAG003"]
    assert len(prag3) == 3
