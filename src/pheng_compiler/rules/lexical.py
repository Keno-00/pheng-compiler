"""Lexical & grammatical norms rules (LEX002-LEX004), grounded in ICE-PHI and Philippine standards."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

# Researched legitimate Standard Philippine English forms (ICE-PHI / Bautista)
# explicitly whitelisted so they are never falsely flagged.
WHITELISTED_PHENG_FORMS: frozenset[str] = frozenset(
    {
        "avail of",
        "for a while",
        "based from",
        "fill up",
        "in the meantime",
        "for the meantime",
        "kindly",
        "for your reference",
        "rest assured",
        "please be advised",
    }
)

_UNCONTEXTUALIZED_UNIT_PATTERNS: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm)?\s+(?:EST|EDT|PST|PDT|CST|MST)\b"),
        ("Include Philippine Standard Time (PHT / UTC+8) alongside foreign timezones.",),
    ),
    (
        re.compile(r"\b\d+(?:\.\d+)?\s*(?:degrees?\s+)?Fahrenheit\b", re.IGNORECASE),
        ("Provide Celsius (°C) values alongside or instead of Fahrenheit.",),
    ),
    (
        re.compile(r"\b\d+(?:\.\d+)?\s+miles\b", re.IGNORECASE),
        ("Provide kilometers (km) alongside or instead of miles.",),
    ),
)

_WORDINESS_MAP: dict[str, tuple[str, ...]] = {
    "utilize": ("use",),
    "utilizes": ("uses",),
    "utilized": ("used",),
    "utilizing": ("using",),
    "at this point in time": ("at present", "currently", "now"),
    "in order to": ("to",),
    "due to the fact that": ("because", "since"),
    "avail yourself of": ("avail of", "make use of"),
    "avail themselves of": ("avail of", "make use of"),
    "with regards to": ("regarding", "with regard to"),
}
_WORDINESS_PATTERNS = compile_phrase_patterns(_WORDINESS_MAP)

_NONSTANDARD_GENERAL_MAP: dict[str, tuple[str, ...]] = {
    "irregardless": ("regardless",),
    "could of": ("could have",),
    "should of": ("should have",),
    "would of": ("would have",),
    "alot": ("a lot",),
    "suppose to": ("supposed to",),
    "use to": ("used to",),
}
_NONSTANDARD_GENERAL_PATTERNS = compile_phrase_patterns(_NONSTANDARD_GENERAL_MAP)

# 'cope up with' is documented in colloquial/mesolectal PhEng, but avoided in formal/academic Standard PhEng.
_NONSTANDARD_FORMAL_MAP: dict[str, tuple[str, ...]] = {
    "cope up with": ("cope with", "keep up with"),
    "cope up": ("cope", "keep up"),
}
_NONSTANDARD_FORMAL_PATTERNS = compile_phrase_patterns(_NONSTANDARD_FORMAL_MAP)

_LEX_CORPUS_CITATIONS: tuple[str, ...] = (
    "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
    "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
    "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
)


class LEX002UnitLocaleRule(Rule):
    metadata = RuleMetadata(
        code="LEX002",
        family=RuleFamily.LEX,
        title="Uncontextualized US Units or Timezone",
        default_severity=Severity.INFO,
        summary="Advises pairing US-only units/timezones (EST/PST, Fahrenheit, miles) with PHT/metric.",
        rationale=(
            "Under Philippine statutory standards, the country uses Philippine Standard Time (PHT / UTC+8) "
            "and the metric system. Defaulting silently to US units or EST/PST creates friction for Filipino readers."
        ),
        linguistic_basis="Philippine statutory measurement and timezone conventions.",
        agent_directive="Please include PHT (UTC+8), Celsius, or kilometers alongside foreign units or timezones.",
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        citations=(
            "Republic Act No. 10535 (Philippine Standard Time Act of 2013).",
            "Batas Pambansa Blg. 8 (An Act Defining the Metric System and Its Units, Philippines).",
        ),
        examples_bad=("The session starts at 9:00 AM EST when temperatures reach 85 Fahrenheit.",),
        examples_good=("The session starts at 9:00 AM EST (10:00 PM PHT) when temperatures reach 29 °C.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        if "PHT" in doc.masked_text or "UTC+8" in doc.masked_text:
            active_patterns = _UNCONTEXTUALIZED_UNIT_PATTERNS[1:]
        else:
            active_patterns = _UNCONTEXTUALIZED_UNIT_PATTERNS

        diagnostics: list[Diagnostic] = []
        for pattern, suggestions in active_patterns:
            for match in pattern.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=f"Uncontextualized non-Philippine unit or timezone '{matched}'.",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


class LEX003CorporateWordinessRule(Rule):
    metadata = RuleMetadata(
        code="LEX003",
        family=RuleFamily.LEX,
        title="Stiff Corporate Wordiness",
        default_severity=Severity.INFO,
        summary="Flags bloated expressions ('utilize', 'at this point in time', 'with regards to').",
        rationale=(
            "Clear Philippine English replaces padded bureaucratic phrases with crisp words "
            "(and uses standard PhEng 'avail of' rather than awkward 'avail yourself of')."
        ),
        linguistic_basis="Standard Philippine English usage guides and ICE-PHI collocations.",
        agent_directive="Kindly replace the bloated phrase with its crisp Standard Philippine English equivalent.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS,
        examples_bad=("At this point in time, you can utilize this form with regards to your claim.",),
        examples_good=("Currently, you can use this form regarding your claim.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_WORDINESS_PATTERNS,
            message_template="Wordy or non-idiomatic phrasing '{matched}' detected.",
        )


class LEX004GrammaticalNormRule(Rule):
    metadata = RuleMetadata(
        code="LEX004",
        family=RuleFamily.LEX,
        title="Non-Standard Grammatical Form",
        default_severity=Severity.WARNING,
        summary="Flags non-standard errors ('irregardless', 'could of', 'alot'; 'cope up with' in formal/academic).",
        rationale=(
            "While educated Standard PhEng embraces established Philippine norms ('avail of', 'based from', "
            "'for a while'), clear errors like 'irregardless' and 'could of' undermine formal credibility."
        ),
        linguistic_basis="Acrolectal Standard Philippine English grammar vs. non-standard forms (ICE-PHI).",
        agent_directive="Please replace the non-standard form with the educated Standard Philippine English equivalent.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS,
        examples_bad=("Irregardless of the delay, we could of managed to cope up with the load.",),
        examples_good=("Regardless of the delay, we could have managed to cope with the load.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_NONSTANDARD_GENERAL_PATTERNS,
            message_template="Non-standard form '{matched}' detected.",
        )
        if profile.name.value in {"formal", "academic", "academic-intl"}:
            diagnostics.extend(
                self.scan_phrase_table(
                    doc=doc,
                    severity=severity,
                    entries=_NONSTANDARD_FORMAL_PATTERNS,
                    message_template=(
                        "Colloquial PhEng form '{matched}' should be avoided in formal/academic register."
                    ),
                )
            )
        return diagnostics


RULES: tuple[Rule, ...] = (
    LEX002UnitLocaleRule(),
    LEX003CorporateWordinessRule(),
    LEX004GrammaticalNormRule(),
)
