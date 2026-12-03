"""Tests for deterministic quantitative stylometry and participial disambiguation."""

from __future__ import annotations

from pheng_compiler.compiler import compile_text
from pheng_compiler.parser import parse_document
from pheng_compiler.stylometry import analyze_stylometry


def test_tricolon_detection_and_citation_guard() -> None:
    doc = parse_document(
        "Prior studies (Bautista, Lising, & Dayag, 2004) examined policy, governance, and compliance. "
        "The team also tested speed, accuracy, and latency. "
        "We compared models, layers, and profiles.\n\n"
        "Finally, this paper evaluated clarity, tone, and structure."
    )
    prof = analyze_stylometry(doc)
    # Parenthetical citation (Bautista, Lising, & Dayag, 2004) must be excluded.
    assert len(prof.tricolon_matches) == 4
    assert all("2004" not in m.text for m in prof.tricolon_matches)
    assert prof.tricolon_per_100_words > 0.65


def test_antithesis_and_dramatic_colon_guards() -> None:
    doc = parse_document(
        "Note: Always verify server availability at 10:30 before running migrations.\n\n"
        "Here are the configuration options:\n\n"
        "- Option one works cleanly.\n"
        "- Option two also works.\n\n"
        "This issue is not a hardware limit, but a scheduling bug. "
        "The deeper question remains open: can deterministic routing outperform heuristics here? "
        "We chose direct tracing rather than sampling, and we know why it wins: "
        "explicit telemetry exposes every latency spike across queues."
    )
    prof = analyze_stylometry(doc)
    # "Note:", timestamp "10:30", and paragraph-ending list lead-in "options:" must be excluded.
    assert len(prof.dramatic_colon_matches) == 2
    assert len(prof.antithesis_matches) >= 2


def test_sentence_length_cv_and_opener_entropy() -> None:
    uniform_doc = parse_document(
        "The system loads the input. The system validates the schema. "
        "The system checks the rules. The system prints the score."
    )
    uniform_prof = analyze_stylometry(uniform_doc)
    assert uniform_prof.sentence_length_cv == 0.0
    assert uniform_prof.opener_entropy == 0.0

    varied_doc = parse_document(
        "First, the parser reads raw Markdown blocks and preserves exact character offsets. "
        "Next, rules run. "
        "Because aspectual framing clarifies event state, each clause also tracks temporal markers across paragraphs. "
        "Finally, JSON output summarizes scores."
    )
    varied_prof = analyze_stylometry(varied_doc)
    assert varied_prof.sentence_length_cv > 0.35
    assert varied_prof.opener_entropy == 1.0


def test_participial_adjective_disambiguation_avoids_tense_false_positives() -> None:
    # "25 cited rule classes" and "tied to" must not be misclassified as finite past_simple verbs.
    prose = (
        "The analyzer currently uses Python 3.12 and 26 cited rule classes to verify drafts. "
        "In addition, these deterministic rules are fast, offline, auditable, and tied to explicit citations."
    )
    result = compile_text(prose, profile="general", strict=True)
    assert result.passed is True
    assert result.score.overall == 100
    assert result.diagnostics == ()
    assert "stylometry" in result.stats
