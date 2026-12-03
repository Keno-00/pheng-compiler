"""Pragmatics & polite register rules (PRAG001-PRAG004)."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_BRUSQUE_MAP: dict[str, tuple[str, ...]] = {
    "you must immediately": ("please prioritize", "it is advisable to promptly"),
    "just do": ("you may", "kindly"),
    "simply run": ("you can run", "please run"),
    "simply click": ("please select", "you may click"),
    "obviously,": ("as expected,", "notably,"),
    "clearly, you failed to": ("it appears there was an issue with",),
    "you failed to": ("it seems this step was missed:", "you may want to review"),
    "wrong!": ("actually, that is not quite right.",),
}
_BRUSQUE_PATTERNS = compile_phrase_patterns(_BRUSQUE_MAP)

_REGISTER_CLASH_MAP: dict[str, tuple[str, ...]] = {
    "crushing it": ("performing very well", "making strong progress"),
    "super stoked": ("glad", "pleased"),
    "move the needle": ("make a measurable difference",),
    "double-click on": ("examine closely", "look into"),
    "low-hanging fruit": ("immediate wins", "straightforward improvements"),
    "circle back": ("follow up", "return to this"),
    "boil the ocean": ("overcomplicate the scope",),
    "10x": ("substantially faster", "significantly more productive"),
    "heretofore": ("until now", "previously"),
    "aforementioned": ("mentioned earlier", "noted above"),
    "thereunto": ("to that",),
    "whereby": ("through which", "in which"),
}
_REGISTER_CLASH_PATTERNS = compile_phrase_patterns(_REGISTER_CLASH_MAP)

_CONTRACTION_RE = re.compile(
    r"(?<![A-Za-z0-9_])("
    r"don't|can't|won't|isn't|aren't|wasn't|weren't|haven't|hasn't|hadn't|"
    r"doesn't|didn't|couldn't|wouldn't|shouldn't|gonna|wanna|kinda|gotta|ain't"
    r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)

_WARM_CLOSING_RE = re.compile(
    r"\b(?:please\s+let\s+me\s+know|feel\s+free\s+to|happy\s+to\s+help|glad\s+to\s+assist|"
    r"should\s+you\s+need|if\s+you\s+have\s+(?:any\s+)?questions|kindly\s+reach\s+out|"
    r"do\s+let\s+me\s+know|hope\s+this\s+(?:helps|clarifies)|thank\s+you|best\s+regards)\b",
    re.IGNORECASE,
)


class PRAG001BrusqueDirectiveRule(Rule):
    metadata = RuleMetadata(
        code="PRAG001",
        family=RuleFamily.PRAG,
        title="Overly Blunt or Brusque Directive",
        default_severity=Severity.WARNING,
        summary="Flags dismissive or abrupt Western imperatives ('Just do', 'Obviously,', 'You failed to').",
        rationale=(
            "Standard Philippine English values relational courtesy and face-saving framing "
            "when giving instructions or correcting mistakes."
        ),
        linguistic_basis="Philippine English politeness norms and indirectness strategies (Bautista).",
        agent_directive=(
            "Soften the brusque phrasing into courteous, constructive Standard Philippine English "
            "(e.g., 'please', 'kindly', 'you may want to', 'it appears that')."
        ),
        examples_bad=("Obviously, you failed to check the logs. Simply run the reset.",),
        examples_good=("It appears the logs were not checked yet. Please run the reset to verify.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_BRUSQUE_PATTERNS,
            message_template="Overly blunt or brusque phrasing '{matched}' detected.",
        )


class PRAG002RegisterClashRule(Rule):
    metadata = RuleMetadata(
        code="PRAG002",
        family=RuleFamily.PRAG,
        title="Register Clash (Startup Jargon or Archaic Legalese)",
        default_severity=Severity.WARNING,
        summary="Flags Silicon Valley corporate slang and stiff archaic legalese.",
        rationale=(
            "Educated Philippine English maintains a poised, accessible middle-to-formal register "
            "without US tech-bro slang ('crushing it', 'double-click on') or stiff legalese ('heretofore')."
        ),
        linguistic_basis="Acrolectal register consistency in Philippine English prose.",
        agent_directive="Replace the register-clashing idiom with clear, educated Standard Philippine English.",
        examples_bad=("Let us double-click on the low-hanging fruit heretofore mentioned.",),
        examples_good=("Let us examine the straightforward improvements mentioned earlier.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_REGISTER_CLASH_PATTERNS,
            message_template="Register-clashing expression '{matched}' detected.",
        )


class PRAG003CasualContractionRule(Rule):
    metadata = RuleMetadata(
        code="PRAG003",
        family=RuleFamily.PRAG,
        title="Informal Contraction in Educated/Formal Register",
        default_severity=Severity.INFO,
        summary="Notes contractions ('don't', 'can't', 'gonna') that should be expanded in formal/academic prose.",
        rationale=(
            "Standard Philippine English in formal, academic, and official correspondence favors "
            "uncontracted auxiliaries ('do not', 'cannot', 'will not') for clarity and poise."
        ),
        linguistic_basis="ICE-PHI formal written vs. conversational register distributions.",
        agent_directive="Expand informal contractions to full forms ('do not', 'cannot', 'going to') for formal clarity.",
        examples_bad=("We don't recommend this approach because it won't scale.",),
        examples_good=("We do not recommend this approach because it will not scale.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for match in _CONTRACTION_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start() : match.end()]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(),
                    end=match.end(),
                    message=f"Informal contraction '{matched}' in Standard PhEng prose.",
                    matched_text=matched,
                    suggestions=("Expand the contraction to its full standard form.",),
                )
            )
        return diagnostics


class PRAG004AbruptClosingRule(Rule):
    metadata = RuleMetadata(
        code="PRAG004",
        family=RuleFamily.PRAG,
        title="Abrupt Closing on Multi-Paragraph Advisory Response",
        default_severity=Severity.INFO,
        summary="Advises ending multi-paragraph user guidance with a brief, courteous PhEng closing.",
        rationale=(
            "In Philippine English interpersonal communication, ending a substantive advisory reply "
            "with a concise, non-sycophantic offer of further help signals warmth and attentiveness."
        ),
        linguistic_basis="Philippine English conversational and advisory closure norms.",
        agent_directive=(
            "Add a brief, natural closing sentence (e.g., 'Please let me know if you would like me to clarify any step.')."
        ),
        examples_bad=("...That completes the migration. (ends abruptly)",),
        examples_good=("...Please let me know if you have any questions about these steps.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        paragraphs = [b for b in doc.blocks if b.kind == "paragraph"]
        total_words = sum(s.word_count for s in doc.sentences)
        if len(paragraphs) < 3 or total_words < 45:
            return []
        tail_text = paragraphs[-1].text
        if not _WARM_CLOSING_RE.search(tail_text):
            last_block = paragraphs[-1]
            return [
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=last_block.start,
                    end=last_block.end,
                    message="Multi-paragraph advisory response ends without a brief courteous closing.",
                    matched_text=tail_text[-60:],
                    suggestions=(
                        "Add a concise, warm closing such as 'Please let me know if you need further clarification.'",
                    ),
                )
            ]
        return []


RULES: tuple[Rule, ...] = (
    PRAG001BrusqueDirectiveRule(),
    PRAG002RegisterClashRule(),
    PRAG003CasualContractionRule(),
    PRAG004AbruptClosingRule(),
)
