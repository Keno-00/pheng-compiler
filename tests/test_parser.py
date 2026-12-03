"""Tests for Markdown-aware prose extraction, offsets, and syntax analysis."""

from pheng_compiler.parser import parse_document


def test_markdown_masking_preserves_exact_offsets_and_ignores_code() -> None:
    text = (
        "# Overview\n\n"
        "Please check `delve into po` and visit [Guide](https://example.com/po).\n\n"
        "```python\n"
        "po = 'delve into'\n"
        "```\n\n"
        "> Quoted po naman.\n\n"
        "Final sentence here.\n"
    )
    doc = parse_document(text)

    # Inline code, fenced code, URL, and blockquote must be masked out.
    assert "delve into po" not in doc.masked_text
    assert "https://example.com/po" not in doc.masked_text
    assert "Quoted po naman" not in doc.masked_text
    # Anchor text inside Markdown link must remain visible at exact offset.
    assert "Guide" in doc.masked_text

    last_sent = doc.sentences[-1]
    assert last_sent.text == "Final sentence here."
    span = doc.span_from_offsets(last_sent.start, last_sent.end)
    assert span.excerpt == "Final sentence here."
    assert span.line == 11
    assert span.col == 1


def test_abbreviations_do_not_break_sentences() -> None:
    text = "Dr. Santos, e.g. from St. Luke's, reviewed Item No. 4 yesterday. She approved it."
    doc = parse_document(text)
    assert len(doc.sentences) == 2
    assert doc.sentences[0].text.startswith("Dr. Santos")
    assert doc.sentences[1].text == "She approved it."


def test_syntax_extracts_verb_chains_and_imperatives() -> None:
    text = "Open the file first. The team has already reviewed the report."
    doc = parse_document(text)
    assert len(doc.sentences) == 2
    assert doc.sentences[0].is_imperative_opening is True
    assert doc.sentences[1].is_imperative_opening is False
    aspects = [vc.tense_aspect for vc in doc.sentences[1].verb_chains]
    assert "present_perfect" in aspects
    assert any(vc.has_aspectual_adverb for vc in doc.sentences[1].verb_chains)


def test_markdown_tables_and_parenthetical_citations_parse_cleanly() -> None:
    text = (
        "| Col A | Col B |\n"
        "| --- | --- |\n"
        "| `AI001` | Rule |\n\n"
        "Grounded in corpus evidence (Llamzon, 1969; Bautista & Bolton, 2008), these rules ensure clarity."
    )
    doc = parse_document(text)
    assert "---" not in doc.masked_text
    citation_sent = doc.sentences[-1]
    assert len(citation_sent.clauses) == 1
