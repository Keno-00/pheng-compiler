"""Tests for context profiles, strict mode, determinism, and scoring."""

from pheng_compiler.compiler import PhengCompiler, compile_text
from pheng_compiler.models import Severity


def test_technical_profile_relaxes_imperative_and_contractions() -> None:
    draft = (
        "Check the service status first. Restart the worker if it isn't running.\n\n"
        "```bash\n"
        "systemctl status worker\n"
        "```\n"
    )
    tech_res = compile_text(draft, profile="technical")
    assert tech_res.passed is True
    assert not any(d.code in {"DISC001", "PRAG003", "PRAG004", "LEX002"} for d in tech_res.diagnostics)

    formal_res = compile_text(draft, profile="formal")
    assert any(d.code == "PRAG003" and d.severity == Severity.WARNING for d in formal_res.diagnostics)


def test_academic_vs_academic_intl_profiles() -> None:
    thesis_draft = (
        "The researcher designed a survey wherein senior high school teachers evaluated the rubric. "
        "Basically, the results suggest positive engagement."
    )
    local_res = compile_text(thesis_draft, profile="academic")
    local_codes = {d.code: d.severity for d in local_res.diagnostics}
    assert "ACAD003" not in local_codes
    assert local_codes.get("ACAD002") == Severity.WARNING

    intl_res = compile_text(thesis_draft, profile="academic-intl")
    intl_codes = {d.code: d.severity for d in intl_res.diagnostics}
    assert intl_codes.get("ACAD003") == Severity.WARNING
    assert intl_codes.get("ACAD002") == Severity.ERROR


def test_strict_mode_promotes_warnings_to_errors_and_fails_exit_code() -> None:
    draft = "It is not just fast, but reliable in daily operations."
    normal = compile_text(draft, profile="general", strict=False)
    assert normal.passed is True
    assert normal.exit_code == 0
    assert normal.score.warning_count >= 1

    strict = compile_text(draft, profile="general", strict=True)
    assert strict.passed is False
    assert strict.exit_code == 1
    assert strict.score.error_count >= 1


def test_disabled_rules_and_determinism() -> None:
    draft = "Let's delve into this issue po."
    compiler = PhengCompiler()
    res1 = compiler.compile(draft)
    res2 = compiler.compile(draft)
    assert res1.to_json() == res2.to_json()

    filtered = compiler.compile(draft, disabled_rules=["AI001", "PUR001"])
    assert filtered.passed is True
    assert filtered.diagnostics == ()
