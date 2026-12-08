"""Pragmatics & polite register rules (PRAG001, PRAG003-PRAG005)."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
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

_CONTRACTION_RE = re.compile(
    r"(?<![A-Za-z0-9_])("
    r"(?:don|can|won|isn|aren|wasn|weren|haven|hasn|hadn|doesn|didn|couldn|wouldn|shouldn|ain)['’]t|"
    r"(?:it|that|there|here|what|who|he|she|let)['’]s|"
    r"(?:we|they|you)['’]re|i['’]m|"
    r"(?:i|we|they|you)['’](?:ve|ll|d)|"
    r"gonna|wanna|kinda|gotta"
    r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)

_WARM_CLOSING_RE = re.compile(
    r"\b(?:please\s+let\s+(?:me|us)\s+know|do\s+let\s+(?:me|us)\s+know|let\s+(?:me|us)\s+know|"
    r"feel\s+free\s+to|happy\s+to\s+help|glad\s+to\s+assist|we\s+remain\s+available|"
    r"should\s+you\s+need|if\s+you\s+have\s+(?:any\s+)?questions|kindly\s+reach\s+out|"
    r"please\s+do\s+not\s+hesitate\s+to|we\s+look\s+forward\s+to|"
    r"hope\s+this\s+(?:helps|clarifies)|thank\s+you(?:\s+for\s+your)?|best\s+regards|"
    r"sincerely|respectfully|for\s+your\s+(?:guidance|information\s+and\s+guidance)|"
    r"your\s+prompt\s+attention)\b",
    re.IGNORECASE,
)

_PLEONASM_AND_ARCHAISM_MAP: dict[str, tuple[str, ...]] = {
    "kindly please": ("please", "kindly"),
    "please kindly": ("please", "kindly"),
    "as per": ("according to", "under", "in accordance with"),
    "for your perusal": ("for your review", "for your reference"),
    "please be guided accordingly": ("for your guidance", "please take note of these guidelines"),
    "herewith": ("attached", "with this document"),
    "hereto": ("to this document",),
    "aforementioned": ("mentioned earlier", "above"),
    "duly noted": ("noted", "acknowledged"),
}
_PLEONASM_AND_ARCHAISM_PATTERNS = compile_phrase_patterns(_PLEONASM_AND_ARCHAISM_MAP)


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
        linguistic_basis="Philippine English politeness norms and indirectness strategies (Gonzalez; Bautista).",
        agent_directive=(
            "Kindly soften the brusque phrasing into courteous, constructive Standard Philippine English "
            "(e.g., `please`, `kindly`, `you may want to`, `it appears that`)."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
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


class PRAG003CasualContractionRule(Rule):
    metadata = RuleMetadata(
        code="PRAG003",
        family=RuleFamily.PRAG,
        title="Informal Contraction in Educated/Formal Register",
        default_severity=Severity.INFO,
        summary="Notes contractions ('don't', 'can't', 'gonna') that should be expanded in formal/academic prose.",
        rationale=(
            "Corpus evidence from ICE-PHI and Philippine thesis studies demonstrates that formal, "
            "academic, and official Philippine English prose avoids colloquial contractions."
        ),
        linguistic_basis="ICE-PHI formal written register distributions and Philippine thesis informality studies.",
        agent_directive="For formal clarity, please expand informal contractions to full forms (`do not`, `cannot`, `going to`).",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing.",
        ),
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
        title="Abrupt Closing on Formal Correspondence or Advisory",
        default_severity=Severity.INFO,
        summary="Advises ending multi-paragraph formal correspondence with a courteous PhEng closing.",
        rationale=(
            "In formal Philippine correspondence, memos, and institutional advisories, closing "
            "with a courteous relational formula maintains face-saving politeness (active only in 'formal')."
        ),
        linguistic_basis="Philippine English formal correspondence and pragmatic closure norms.",
        agent_directive=(
            "Please add a brief, formal closing line (e.g., `Please let me know if you need further clarification.`)."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
        ),
        examples_bad=("...That completes the memorandum. (ends abruptly)",),
        examples_good=("...Please let me know if you have any questions regarding this memorandum.",),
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
                    message="Multi-paragraph formal correspondence ends without a courteous closing.",
                    matched_text=tail_text[-60:],
                    suggestions=(
                        "Add a concise closing such as 'Please let me know if you need further clarification.'",
                    ),
                )
            ]
        return []


class PRAG005PolitenessPleonasmAndArchaismRule(Rule):
    metadata = RuleMetadata(
        code="PRAG005",
        family=RuleFamily.PRAG,
        title="Politeness Pleonasm or Bureaucratic Archaism",
        default_severity=Severity.WARNING,
        summary=(
            "Flags stacked politeness pleonasms ('kindly please') and archaic bureaucratic "
            "formulas ('as per', 'for your perusal', 'herewith', 'aforementioned')."
        ),
        rationale=(
            "While single courtesy markers such as 'kindly' and 'for your reference' are established "
            "Standard Philippine English norms, stacking 'kindly please' or relying on archaic "
            "office formulas ('for your perusal', 'as per', 'please be guided accordingly') makes "
            "modern correspondence stiff and redundant."
        ),
        linguistic_basis="Modern Standard Philippine English pragmatic economy vs. colonial-era clerical archaisms.",
        agent_directive=(
            "Kindly keep politeness crisp using one courtesy marker (`please` or `kindly`) and replace "
            "archaic office formulas with clear modern Standard Philippine English."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("Kindly please review the aforementioned memo herewith as per our email.",),
        examples_good=("Please review the attached memo mentioned earlier according to our email.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_PLEONASM_AND_ARCHAISM_PATTERNS,
            message_template="Redundant politeness stack or archaic office formula '{matched}' detected.",
        )


RULES: tuple[Rule, ...] = (
    PRAG001BrusqueDirectiveRule(),
    PRAG003CasualContractionRule(),
    PRAG004AbruptClosingRule(),
    PRAG005PolitenessPleonasmAndArchaismRule(),
)
