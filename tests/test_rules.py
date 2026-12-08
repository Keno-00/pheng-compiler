"""Unit tests covering all 37 strictly cited rules, citation contract, and PhEng precedence."""

import pytest

from pheng_compiler.compiler import compile_text
from pheng_compiler.models import EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.rules import ALL_RULES
from pheng_compiler.rules.base import Rule, RuleRegistry


@pytest.mark.parametrize(
    ("code", "sample", "profile"),
    [
        ("AI001", "Let's delve into the rich tapestry of this architecture.", "general"),
        ("AI002", "It is not just about speed, but also reliability in the long run.", "general"),
        ("AI003", "Please organise the colour palette for the official programme.", "general"),
        ("PUR001", "Kindly wait muna while I check your request po.", "general"),
        ("PUR002", "Salamat for sending the update, pero we need one revision.", "general"),
        ("PUR003", "Mabuhay! As a Filipino, you know how hard traffic can be.", "general"),
        ("DISC001", "Open the terminal. Check the logs immediately.", "general"),
        (
            "DISC003",
            (
                "The Philippine economy relies heavily on remittances and business process services across major urban hubs today.\n\n"
                "Regional infrastructure projects aim to improve logistics between island provinces and metropolitan ports over several years.\n\n"
                "Local universities train thousands of engineering and nursing graduates entering domestic and international labor markets annually."
            ),
            "general",
        ),
        (
            "DISC004",
            "\n".join(
                [
                    "- **Clarity**: Keep messages direct.",
                    "- **Speed**: Respond in one pass.",
                    "- **Tone**: Maintain steady warmth.",
                    "- **Scope**: Focus on user priorities.",
                    "- **Format**: Avoid bloated structures.",
                ]
            ),
            "general",
        ),
        (
            "DISC005",
            "The check ran cleanly. It updated the log. The report is ready.",
            "general",
        ),
        ("DISC006", "The records were incomplete, so the office postponed the audit.", "formal"),
        ("PRAG001", "Obviously, you failed to verify the file. Simply run the reset.", "general"),
        ("PRAG003", "We don't think this option can't work in practice.", "general"),
        (
            "PRAG004",
            (
                "Here is the complete overview of your upcoming renewal process and the supporting documents required by the regional office.\n\n"
                "In addition, please prepare two valid identification cards along with the notarized authorization letter from your department.\n\n"
                "Finally, submit the entire folder at Window 3 before Friday afternoon so the processing clerk can encode your record."
            ),
            "formal",
        ),
        ("PRAG005", "Kindly please review the aforementioned memo as per our agreement.", "formal"),
        ("LEX002", "The maintenance window begins at 9:00 AM EST when ambient temperature hits 85 Fahrenheit.", "general"),
        ("LEX003", "At this point in time, you can utilize this portal with regards to your inquiry.", "general"),
        ("LEX004", "Irregardless of the delay, we could of managed to cope up with the load.", "formal"),
        ("LEX005", "The laboratory acquired new equipments and collected feedbacks.", "formal"),
        ("LEX006", "This delay will result to issues when we discuss about the budget.", "formal"),
        ("LEX007", "All pending items have already been taken cared of by the unit.", "formal"),
        ("LEX008", "We assure that applicants may avail the discount immediately.", "formal"),
        ("LEX009", "This bottleneck is one of the main reason for the scheduling delay.", "formal"),
        ("TENSE001", "The team deployed the patch, updated the schema, and notified users.", "general"),
        ("TENSE002", "The server crashed at midnight, and the monitor restarts without warning.", "general"),
        ("TENSE003", "It is said that maybe the deadline moved, as what they say.", "general"),
        ("TENSE004", "Please wait for a while only while I open the computer and close the light.", "general"),
        (
            "TENSE005",
            (
                "You should submit the signed endorsement form and attach the updated budget sheet "
                "to the regional office tomorrow morning before noon because the audit committee "
                "requires full verification first."
            ),
            "general",
        ),
        ("TENSE006", "The committee has submitted the endorsement report yesterday.", "formal"),
        ("TENSE007", "This study would examine how the algorithm would compute latency.", "academic"),
        ("TENSE008", "Even he was tired, he only had two hours only to finish.", "general"),
        ("ACAD001", "The survey undeniably proves that the intervention 100% confirms our claim.", "academic"),
        ("ACAD002", "Basically, a lot of respondents showed huge improvement!", "academic"),
        ("ACAD003", "The researcher designed an instrument wherein participants rated each item.", "academic-intl"),
        ("ACAD004", "The committee recommended that the university should revise the rubric.", "academic"),
        ("ACAD005", "Participants taking up masteral degrees filled up a survey based from local norms.", "academic-intl"),
    ],
)
def test_every_rule_triggers_on_targeted_input(code: str, sample: str, profile: str) -> None:
    res = compile_text(sample, profile=profile)
    codes = {d.code for d in res.diagnostics}
    assert code in codes, f"Expected {code} in {codes}; diagnostics={res.diagnostics}"


def test_whitelisted_standard_pheng_forms_do_not_false_positive() -> None:
    clean = (
        "Thank you for reaching out. In the meantime, you may avail of the updated schedule "
        "based from the memorandum we shared earlier. Please fill up the attached form and "
        "keep a copy for your reference.\n\n"
        "Please let me know if you have any questions."
    )
    res = compile_text(clean, profile="general")
    assert res.passed is True
    assert res.diagnostics == ()
    assert res.score.overall == 100


def test_pura_ignores_english_words_containing_particle_substrings() -> None:
    text = "The policy, position, language, and database layout remain stable."
    res = compile_text(text, profile="general")
    pur_codes = [d.code for d in res.diagnostics if d.family.value == "PUR"]
    assert pur_codes == []


def test_markdown_tables_and_academic_citations_do_not_false_positive() -> None:
    text = (
        "| Code | Description |\n"
        "| --- | --- |\n"
        "| `A1` | Item |\n"
        "| `A2` | Item |\n"
        "| `A3` | Item |\n"
        "| `A4` | Item |\n\n"
        "Grounded in the monolingual boundary (Llamzon, 1969; Bautista & Bolton, 2008), "
        "these rules ensure clear Standard Philippine English."
    )
    res = compile_text(text, profile="academic", strict=True)
    assert res.passed is True
    assert res.diagnostics == ()


def test_citation_contract_enforced_at_registration() -> None:
    class _UncitedRule(Rule):
        metadata = RuleMetadata(
            code="TEST999",
            family=RuleFamily.AI,
            title="Uncited Rule",
            default_severity=Severity.WARNING,
            summary="Missing citations",
            rationale="None",
            linguistic_basis="None",
            agent_directive="None",
            evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
            citations=(),
        )

        def check(self, doc, profile, severity):
            return []

    with pytest.raises(ValueError, match="at least one verified citation"):
        RuleRegistry([_UncitedRule()])

    for rule in ALL_RULES:
        assert rule.metadata.citations, f"{rule.metadata.code} is missing citations"


def test_pheng_over_ai_slop_precedence_preserves_formal_frame_markers() -> None:
    text = (
        "It is important to note that the findings suggest a clear pattern. "
        "It is worth noting that the participants remained consistent across trials."
    )
    res = compile_text(text, profile="academic", strict=True)
    assert res.passed is True
    assert not any(d.code == "AI001" for d in res.diagnostics)


def test_prag004_is_scoped_strictly_to_formal_profile() -> None:
    multi_para = (
        "Here is the complete overview of your upcoming renewal process and the supporting documents required by the regional office.\n\n"
        "In addition, please prepare two valid identification cards along with the notarized authorization letter from your department.\n\n"
        "Finally, submit the entire folder at Window 3 before Friday afternoon so the processing clerk can encode your record."
    )
    for prof in ("general", "technical", "academic", "academic-intl"):
        res = compile_text(multi_para, profile=prof)
        assert not any(d.code == "PRAG004" for d in res.diagnostics), f"PRAG004 fired in {prof}"

    formal_res = compile_text(multi_para, profile="formal")
    assert any(d.code == "PRAG004" for d in formal_res.diagnostics)
