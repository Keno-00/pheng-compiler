"""Regression suite grounded in raw ChatGPT outputs across all 6 profiles."""

from pheng_compiler.compiler import compile_text


def test_chatgpt_manila_traffic_catches_modal_contrast_slop_and_micro_paragraphs() -> None:
    sample = (
        "Manila's rainy season makes congestion worse.\n\n"
        "Flooding reduces usable road space.\n\n"
        "Accidents create bottlenecks.\n\n"
        "Road construction reduces capacity.\n\n"
        "Jeepneys and trains serve millions, but the system lacks seamless connections.\n\n"
        "The goal shouldn't be to make driving faster for everyone. "
        "It should be to make getting anywhere faster and easier for everyone."
    )
    res = compile_text(sample, profile="general", strict=True)
    codes = {d.code for d in res.diagnostics}
    assert res.passed is False
    assert {"DISC005", "AI001", "AI002"}.issubset(codes)


def test_chatgpt_remote_work_catches_en_dash_bold_bullets() -> None:
    sample = (
        "Here are 5 reasons why good communication matters in remote work:\n\n"
        "1. **Prevents misunderstandings** – Clear communication helps everyone stay aligned.\n"
        "2. **Builds trust and teamwork** – Regular updates keep remote teams connected.\n"
        "3. **Improves productivity** – Clear expectations speed up execution.\n"
        "4. **Solves problems faster** – Open channels surface blockers early.\n"
        "5. **Keeps everyone updated** – Shared visibility prevents duplicate effort.\n"
    )
    res = compile_text(sample, profile="general", strict=True)
    codes = {d.code for d in res.diagnostics}
    assert res.passed is False
    assert "DISC004" in codes


def test_chatgpt_thesis_discussion_catches_ai001_filler_and_preserves_parallel_present() -> None:
    sample = (
        "The findings suggest that AI tools play an important role in helping college students "
        "improve their essay-writing skills. These tools allow students to express ideas clearly "
        "and produce organized essays.\n\n"
        "In addition, AI-powered applications organize drafts, correct errors, and improve vocabulary."
    )
    res = compile_text(sample, profile="academic", strict=True)
    codes = {d.code for d in res.diagnostics}
    assert res.passed is False
    assert "AI001" in codes
    # Timeless present-tense DepEd parallel exposition must not require artificial 'has already' padding.
    assert "TENSE001" not in codes


def test_chatgpt_journal_flood_catches_highlights_the_importance_of() -> None:
    sample = (
        "The study highlights the importance of integrating technological solutions with "
        "community awareness to reduce flood impacts in Metro Manila."
    )
    res = compile_text(sample, profile="academic-intl", strict=True)
    assert res.passed is False
    assert any(d.code == "AI001" for d in res.diagnostics)


def test_chatgpt_ppt_slides_catches_hype_slop_and_allows_bold_colons_in_terse() -> None:
    sample = (
        "- **Online Registration:** Register online.\n"
        "- **Document Submission:** Upload required documents.\n"
        "- **Course Selection:** View available programs.\n"
        "- **Enrollment Tracking:** Monitor application status.\n"
        "- **Notifications:** Receive enrollment updates.\n\n"
        "Together, let us embrace digital transformation for everyone."
    )
    res_terse = compile_text(sample, profile="terse", strict=True)
    codes_terse = {d.code for d in res_terse.diagnostics}
    assert "AI001" in codes_terse
    assert "DISC004" not in codes_terse

    res_gen = compile_text(sample, profile="general", strict=True)
    assert "DISC004" in {d.code for d in res_gen.diagnostics}


def test_pur001_allows_english_raw_data_but_catches_tagalog_enclitic_raw() -> None:
    english_ok = "Please paste the raw data and raw outputs directly."
    res_ok = compile_text(english_ok, profile="general", strict=True)
    assert not any(d.code == "PUR001" for d in res_ok.diagnostics)

    tagalog_bad = "He is coming tomorrow raw po."
    res_bad = compile_text(tagalog_bad, profile="general", strict=True)
    assert any(d.code == "PUR001" and d.matched_text.lower() == "raw" for d in res_bad.diagnostics)
