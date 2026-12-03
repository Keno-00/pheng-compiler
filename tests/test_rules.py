"""Unit tests covering every rule code across all 6 families and false-positive guards."""

import pytest

from pheng_compiler.compiler import compile_text


@pytest.mark.parametrize(
    ("code", "sample", "profile"),
    [
        ("AI001", "Let's delve into the rich tapestry of this architecture.", "general"),
        ("AI002", "It is not just about speed, but also reliability in the long run.", "general"),
        ("AI003", "Please organise the colour palette for the official programme.", "general"),
        (
            "AI004",
            "The system—when tested—showed delays—even under light load—across every node—in the cluster—today.",
            "general",
        ),
        ("PUR001", "Kindly wait muna while I check your request po.", "general"),
        ("PUR002", "Salamat for sending the update, pero we need one revision.", "general"),
        ("PUR003", "Mabuhay! As a Filipino, you know how hard traffic can be.", "general"),
        ("DISC001", "Open the terminal. Check the logs immediately.", "general"),
        ("DISC002", "It failed. We checked it. Logs were empty. Retry failed too.", "general"),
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
        ("PRAG001", "Obviously, you failed to verify the file. Simply run the reset.", "general"),
        ("PRAG002", "Let us double-click on the low-hanging fruit heretofore mentioned.", "general"),
        ("PRAG003", "We don't think this option can't work in practice.", "general"),
        (
            "PRAG004",
            (
                "Here is the complete overview of your upcoming renewal process and the supporting documents required by the regional office.\n\n"
                "In addition, please prepare two valid identification cards along with the notarized authorization letter from your department.\n\n"
                "Finally, submit the entire folder at Window 3 before Friday afternoon so the processing clerk can encode your record."
            ),
            "general",
        ),
        ("LEX001", "Give me a ballpark figure so we do not kick the can down the road.", "general"),
        ("LEX002", "The maintenance window begins at 9:00 AM EST when ambient temperature hits 85 Fahrenheit.", "general"),
        ("LEX003", "At this point in time, you can utilize this portal with regards to your inquiry.", "general"),
        ("LEX004", "Irregardless of the delay, we could of managed to cope up with the load.", "formal"),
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
