"""Pure-English / anti-Taglish guard rules (PUR001-PUR003)."""

from __future__ import annotations

import re

from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_PARTICLE_MAP: dict[str, tuple[str, ...]] = {
    "po": ("kindly", "please", "sir/ma'am (only when addressing directly)"),
    "opo": ("yes", "certainly", "understood"),
    "naman": ("though", "after all", "meanwhile"),
    "lang": ("only", "simply", "just (or 'merely')"),
    "kasi": ("because", "since", "given that"),
    "talaga": ("truly", "genuinely", "indeed"),
    "daw": ("reportedly", "according to"),
    "pala": ("as it turns out", "incidentally"),
    "yata": ("it seems", "apparently", "perhaps"),
    "muna": ("for now", "for the meantime", "first"),
    "ba": ("(use standard English question inversion/auxiliaries)",),
    "di ba": ("is it not", "right"),
    "diba": ("is it not", "right"),
    "nga": ("indeed", "actually", "please"),
    "eh": ("well,", "since"),
    "sana": ("hopefully", "ideally", "I hope that"),
    "grabe": ("remarkably", "severely", "considerably"),
    "bale": ("in effect", "essentially", "that is"),
    "kaso": ("however", "unfortunately"),
    "kumbaga": ("in other words", "in effect"),
    "ayun": ("as a result", "there"),
    "ganun": ("like that", "in that manner"),
    "ganoon": ("like that", "in that manner"),
    "jusko": ("(omit colloquial interjection)",),
    "charot": ("(omit slang; keep register clear and respectful)",),
    "chika": ("update", "story", "discussion"),
    "besh": ("(use neutral respectful address)",),
    "lodi": ("(omit slang)",),
    "kabayan": ("(avoid overfamiliar cultural labeling)",),
}
_PARTICLE_PATTERNS = compile_phrase_patterns(_PARTICLE_MAP)

# Short particles that collide with English all-caps acronyms (e.g., "BA in Linguistics", "PO Box").
_ACRONYM_GUARD_PARTICLES: frozenset[str] = frozenset({"po", "ba", "eh"})

# 'raw' and 'din'/'rin' can collide with English words ("raw data", "loud din");
# flag them only in Tagalog enclitic positions (clause-final or before another particle).
_TAGALOG_RAW_RE = re.compile(
    r"(?<![A-Za-z0-9_])(raw)(?=\s*(?:[.,!?;)]|$|\b(?:po|naman|kasi|talaga|pala|eh|ba|nga)\b))",
    re.IGNORECASE,
)
_TAGALOG_DIN_RIN_RE = re.compile(
    r"(?<![A-Za-z0-9_])(din|rin)(?=\s*(?:[.,!?;)]|$|\b(?:po|naman|kasi|talaga|pala|eh|ba|nga)\b))",
    re.IGNORECASE,
)

_LEXICAL_CODE_SWITCH_MAP: dict[str, tuple[str, ...]] = {
    "kumusta": ("hello", "how are you doing"),
    "kamusta": ("hello", "how are you doing"),
    "salamat": ("thank you", "many thanks"),
    "maraming salamat": ("thank you very much",),
    "walang anuman": ("you are welcome", "glad to help"),
    "pasensya": ("apologies", "please bear with us"),
    "pasensiya": ("apologies", "please bear with us"),
    "hindi": ("no", "not"),
    "pero": ("however", "but"),
    "tapos": ("afterward", "and then"),
    "parang": ("it seems like", "as though"),
    "sobra": ("excessively", "very"),
    "medyo": ("somewhat", "slightly"),
    "basta": ("as long as", "provided that"),
    "siguro": ("perhaps", "possibly"),
    "syempre": ("naturally", "of course"),
    "siyempre": ("naturally", "of course"),
    "tara": ("let us proceed", "let us get started"),
    "ingat": ("take care", "stay safe"),
    "ayan": ("there it is", "with that"),
    "eto": ("here is",),
    "heto": ("here is",),
    "naku": ("unfortunately", "oh dear"),
}
_LEXICAL_CODE_SWITCH_PATTERNS = compile_phrase_patterns(_LEXICAL_CODE_SWITCH_MAP)

_PATRONIZING_OPENERS: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(r"\bmabuhay\b[!,.]?", re.IGNORECASE),
        ("Open with a grounded, respectful Standard English greeting or direct framing.",),
    ),
    (
        re.compile(
            r"\bas\s+a\s+filipino,?\s+you\s+(?:know|understand|probably)\b",
            re.IGNORECASE,
        ),
        ("Avoid essentializing cultural generalizations; address the specific topic directly.",),
    ),
    (
        re.compile(r"\bhello,?\s+my\s+filipino\s+friend\b", re.IGNORECASE),
        ("Use a natural, neutral greeting without cultural caricature.",),
    ),
)

_PUR_LINGUISTIC_CITATIONS: tuple[str, ...] = (
    "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
    "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
    "Bautista, M. L. S., & Bolton, K. (Eds.). (2008). Philippine English: Linguistic and Literary Perspectives. Hong Kong University Press.",
)


class PUR001TagalogParticleRule(Rule):
    metadata = RuleMetadata(
        code="PUR001",
        family=RuleFamily.PUR,
        title="Tagalog Discourse Particle in Pure PhEng",
        default_severity=Severity.ERROR,
        summary="Flags Tagalog/Filipino discourse particles (po, naman, lang, kasi, etc.) in Standard PhEng.",
        rationale=(
            "Educated Standard Philippine English conveys politeness, evidentiality, and aspectual nuance "
            "through English lexical/syntactic periphrasis rather than inserting Tagalog particles."
        ),
        linguistic_basis="Acrolectal Standard Philippine English register boundary (no Taglish mixing).",
        agent_directive=(
            "Please remove the Tagalog discourse particle and express its pragmatic nuance through Standard "
            "Philippine English periphrasis (e.g., `kindly`, `for the meantime`, `reportedly`, `as it turns out`)."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_PUR_LINGUISTIC_CITATIONS,
        examples_bad=("Kindly wait muna while I check your request po.",),
        examples_good=("Please wait for the meantime while I review your request.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS Oral Comm (Joos Formal/Consultative) & CHED Purposive Communication: Monolingual Standard Register",
        deped_goal="Express Filipino pragmatic nuances through crisp Standard English periphrasis rather than Tagalog enclitics.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        raw_diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_PARTICLE_PATTERNS,
            message_template=(
                "Tagalog discourse particle '{matched}' violates Strictly Standard English register."
            ),
        )
        # Guard against all-caps English acronyms like "BA" (Bachelor of Arts) or "PO" (Purchase Order / Post Office).
        diagnostics: list[Diagnostic] = [
            d
            for d in raw_diagnostics
            if not (d.matched_text.isupper() and d.matched_text.lower() in _ACRONYM_GUARD_PARTICLES)
        ]
        for match in _TAGALOG_RAW_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start(1) : match.end(1)]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(1),
                    end=match.end(1),
                    message=f"Tagalog discourse particle '{matched}' violates Strictly Standard English register.",
                    matched_text=matched,
                    suggestions=("reportedly", "supposedly"),
                )
            )
        for match in _TAGALOG_DIN_RIN_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start(1) : match.end(1)]
            if matched.isupper():
                continue
            # Avoid English noun phrase "a/the/loud/deafening din".
            prefix_low = doc.masked_text[max(0, match.start(1) - 18) : match.start(1)].lower().rstrip()
            if matched.lower() == "din" and prefix_low.endswith((" a", " the", " loud", " deafening", " constant")):
                continue
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(1),
                    end=match.end(1),
                    message=f"Tagalog discourse particle '{matched}' violates Strictly Standard English register.",
                    matched_text=matched,
                    suggestions=("also", "as well", "too"),
                )
            )
        return diagnostics


class PUR002CodeSwitchingLexemeRule(Rule):
    metadata = RuleMetadata(
        code="PUR002",
        family=RuleFamily.PUR,
        title="Tagalog Lexical Code-Switching",
        default_severity=Severity.ERROR,
        summary="Flags Tagalog/Filipino words or greetings mixed into Standard PhEng prose.",
        rationale=(
            "AI assistants often overcorrect toward Taglish when addressing Filipino users. "
            "This compiler enforces pure, educated English vocabulary."
        ),
        linguistic_basis="Monolingual Standard Philippine English norm.",
        agent_directive="Kindly replace the Tagalog word or phrase with its Standard Philippine English equivalent.",
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_PUR_LINGUISTIC_CITATIONS,
        examples_bad=("Salamat for sharing the update, pero we still need the revised file.",),
        examples_good=("Thank you for sharing the update; however, we still need the revised file.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="DepEd K-12/MATATAG & SHS Oral Comm: Register Consistency in Standard English",
        deped_goal="Maintain monolingual Standard Philippine English vocabulary without code-switching.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_LEXICAL_CODE_SWITCH_PATTERNS,
            message_template="Tagalog lexical code-switching '{matched}' is not permitted in Standard PhEng.",
        )


class PUR003StereotypicalOpenerRule(Rule):
    metadata = RuleMetadata(
        code="PUR003",
        family=RuleFamily.PUR,
        title="Patronizing or Stereotypical Cultural Opener",
        default_severity=Severity.WARNING,
        summary="Flags tokenistic greetings or cultural stereotyping directed at Filipino readers.",
        rationale=(
            "2025-2026 World Englishes and NLP studies document how generative models caricature "
            "Outer-Circle varieties when prompted to localize, undermining credibility."
        ),
        linguistic_basis="Outer-Circle LLM caricature findings and Philippine pragmatic norms.",
        agent_directive="Please replace the tokenistic opener with a natural, respectful greeting or direct topic framing.",
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Park, Jeong, & Kim (EMNLP 2026). Impact of English Editing on AI Detector Scores for Non-Native Manuscripts.",
            "Bautista, M. L. S., & Bolton, K. (Eds.). (2008). Philippine English: Linguistic and Literary Perspectives. Hong Kong University Press.",
        ),
        examples_bad=("Mabuhay! As a Filipino, you know how hard traffic is.",),
        examples_good=("Good day. Commuting delays can make scheduling difficult, so here is a practical approach.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="DepEd MATATAG Big Idea 3 & CHED Purposive Communication: Culturally Grounded, Non-Stereotypical Framing",
        deped_goal="Address Filipino readers with natural, respectful professionalism without patronizing cultural tropes.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for pattern, suggestions in _PATRONIZING_OPENERS:
            for match in pattern.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=f"Patronizing or stereotypical cultural opener '{matched}' detected.",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


RULES: tuple[Rule, ...] = (
    PUR001TagalogParticleRule(),
    PUR002CodeSwitchingLexemeRule(),
    PUR003StereotypicalOpenerRule(),
)
