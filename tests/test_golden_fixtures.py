"""Golden fixture tests comparing AI-slop, Taglish, calques, Standard PhEng, and Philippine theses."""

from pheng_compiler.compiler import compile_text


def test_western_ai_slop_draft_fails() -> None:
    draft = (
        "Without further ado, let's dive in and delve into the rich tapestry of your deployment workflow!\n\n"
        "In today's fast-paced world, it's not about speed—it's about trust. "
        "Please organise your colour tokens in the main programme."
    )
    res = compile_text(draft, profile="general")
    assert res.passed is False
    assert res.exit_code == 1
    codes = {d.code for d in res.diagnostics}
    assert {"AI001", "AI002", "AI003"}.issubset(codes)


def test_taglish_overcorrection_draft_fails() -> None:
    draft = (
        "Mabuhay! Kumusta? Kindly wait muna while I check your document po.\n\n"
        "Salamat for the patience, pero we still need one signature."
    )
    res = compile_text(draft, profile="general")
    assert res.passed is False
    assert res.exit_code == 1
    codes = {d.code for d in res.diagnostics}
    assert {"PUR001", "PUR002", "PUR003"}.issubset(codes)


def test_malformed_calque_draft_fails() -> None:
    draft = (
        "Please wait for a while only while I open the computer. "
        "Earlier, the team submitted the report, and the supervisor signs it without delay."
    )
    res = compile_text(draft, profile="general")
    assert res.passed is False
    assert res.exit_code == 1
    codes = {d.code for d in res.diagnostics}
    assert "TENSE004" in codes


def test_authentic_standard_educated_pheng_draft_passes_high_score() -> None:
    draft = (
        "Thank you for sharing the updated schedule. Because the regional office requires complete "
        "verification prior to Friday's cut-off, we have already prepared the endorsement memo and "
        "attached the supporting records for your reference.\n\n"
        "In addition, our team is currently reviewing the remaining entries so that you may avail of "
        "the expedited processing window. In the meantime, kindly check that your contact details "
        "match your identification card.\n\n"
        "Please let me know if you need any further clarification or assistance."
    )
    res = compile_text(draft, profile="general", strict=True)
    assert res.passed is True
    assert res.exit_code == 0
    assert res.score.overall >= 85
    assert res.score.error_count == 0


def test_philippine_thesis_prose_passes_academic_but_flags_localisms_in_intl() -> None:
    thesis_excerpt = (
        "The researcher administered a structured questionnaire wherein thirty senior high school "
        "instructors rated each discourse module across three criteria.\n\n"
        "It is important to note that the preliminary scores suggest steady gains in cohesive "
        "transitions across drafts. However, individual variance indicates that additional scaffolding "
        "remains helpful for novice writers.\n\n"
        "Consequently, the curriculum panel recommended that the department integrate explicit "
        "metadiscourse workshops prior to the final thesis defense."
    )
    local_res = compile_text(thesis_excerpt, profile="academic", strict=True)
    assert local_res.passed is True
    assert local_res.exit_code == 0
    assert local_res.score.overall == 100

    intl_res = compile_text(thesis_excerpt, profile="academic-intl", strict=True)
    assert intl_res.passed is False
    assert {d.code for d in intl_res.diagnostics} == {"ACAD003"}


def test_overboosted_informal_and_british_mandative_academic_draft_fails() -> None:
    bad_academic = (
        "Basically, a lot of respondents showed huge improvement! "
        "The survey undeniably proves that our method works across every group.\n\n"
        "Therefore, the panel recommended that the institution should adopt the rubric immediately."
    )
    res = compile_text(bad_academic, profile="academic", strict=True)
    assert res.passed is False
    assert res.exit_code == 1
    codes = {d.code for d in res.diagnostics}
    assert {"ACAD001", "ACAD002", "ACAD004"}.issubset(codes)
