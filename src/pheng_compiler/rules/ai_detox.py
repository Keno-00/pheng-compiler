"""AI-prose detox rules (AI001-AI004): remove Western LLM clichés and spelling drift."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_CLICHE_MAP: dict[str, tuple[str, ...]] = {
    "delve into": ("examine", "look closely at", "review"),
    "delving into": ("examining", "reviewing"),
    "rich tapestry": ("varied background", "broad mix", "complex reality"),
    "in today's fast-paced world": ("at present", "today", "in current practice"),
    "it's important to note that": ("notably,", "please note that", "importantly,"),
    "it is important to note that": ("please note that", "notably,"),
    "it's worth noting that": ("notably,", "it is helpful to note that"),
    "it is worth noting that": ("notably,", "as a helpful note,"),
    "game-changer": ("major shift", "significant improvement"),
    "game changer": ("major shift", "significant improvement"),
    "testament to": ("clear evidence of", "reflection of"),
    "navigate the complexities": ("work through the details", "address the requirements"),
    "navigating the complexities": ("working through the details", "handling the requirements"),
    "realm of": ("field of", "area of"),
    "without further ado": ("to begin,", "here is the breakdown:"),
    "let's dive in": ("let us look at the details", "here is how it works"),
    "dive into": ("examine", "review"),
    "unpack this": ("break this down", "explain this clearly"),
    "double-edged sword": ("mixed blessing", "trade-off"),
    "at the end of the day": ("ultimately", "in the end"),
}
_CLICHE_PATTERNS = compile_phrase_patterns(_CLICHE_MAP)

_RHETORICAL_CONTRAST_RE = (
    (
        re.compile(
            r"\b(?:it['’]s|it\s+is)\s+not\s+(?:just\s+)?about\s+[^.!?\n]{2,60}?"
            r"[—\-:,;]+\s*(?:it['’]s|it\s+is)\s+about\b",
            re.IGNORECASE,
        ),
        ("State the main point directly without the staged contrast frame.",),
    ),
    (
        re.compile(
            r"\bnot\s+just\s+[^.!?\n]{2,45}?,\s+but\s+(?:also\s+)?(?:a\s+|an\s+|the\s+)?[^.!?\n]{2,45}",
            re.IGNORECASE,
        ),
        ("Use direct coordination ('both X and Y' or 'X as well as Y') instead of the formulaic contrast.",),
    ),
    (
        re.compile(
            r"\bmore\s+than\s+just\s+[A-Za-z][^.!?\n]{2,40}\b",
            re.IGNORECASE,
        ),
        ("Name the concrete function or role directly.",),
    ),
)

_BRITISH_SPELLING_MAP: dict[str, tuple[str, ...]] = {
    "colour": ("color",),
    "colours": ("colors",),
    "favour": ("favor",),
    "favours": ("favors",),
    "favourable": ("favorable",),
    "behaviour": ("behavior",),
    "behaviours": ("behaviors",),
    "organise": ("organize",),
    "organises": ("organizes",),
    "organised": ("organized",),
    "organisation": ("organization",),
    "realise": ("realize",),
    "realises": ("realizes",),
    "realised": ("realized",),
    "centre": ("center",),
    "centres": ("centers",),
    "programme": ("program",),
    "programmes": ("programs",),
    "analyse": ("analyze",),
    "analyses": ("analyzes",),
    "analysed": ("analyzed",),
    "travelling": ("traveling",),
    "cancelled": ("canceled",),
    "defence": ("defense",),
    "catalogue": ("catalog",),
    "neighbour": ("neighbor",),
    "neighbours": ("neighbors",),
    "labour": ("labor",),
    "honour": ("honor",),
    "prioritise": ("prioritize",),
    "recognise": ("recognize",),
    "utilize": ("use",),
}
# Keep AI003 strictly for Commonwealth/British spelling drift (exclude 'utilize' which belongs to LEX003).
_BRITISH_SPELLING_ONLY = {k: v for k, v in _BRITISH_SPELLING_MAP.items() if k != "utilize"}
_BRITISH_PATTERNS = compile_phrase_patterns(_BRITISH_SPELLING_ONLY)

_EM_DASH_RE = re.compile(r"—|(?<!-)--(?!-)")


class AI001ClicheDetoxRule(Rule):
    metadata = RuleMetadata(
        code="AI001",
        family=RuleFamily.AI,
        title="Generic Western LLM Cliché",
        default_severity=Severity.ERROR,
        summary="Flags high-frequency Western AI stock phrases and throat-clearing clichés.",
        rationale=(
            "Stock LLM idioms signal synthetic Western boilerplate and dilute the clarity, "
            "directness, and grounded tone expected in educated Philippine English."
        ),
        linguistic_basis=(
            "Standard Philippine English prose favors clear, courteous exposition over "
            "inflated Anglo-American marketing metaphors."
        ),
        agent_directive=(
            "Replace the flagged LLM stock phrase with plain, specific Standard Philippine English "
            "that states the idea directly."
        ),
        examples_bad=("Let's delve into the rich tapestry of this policy.",),
        examples_good=("Let us examine how this policy works in practice.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_CLICHE_PATTERNS,
            message_template="Generic AI prose cliché '{matched}' detected.",
        )


class AI002RhetoricalContrastRule(Rule):
    metadata = RuleMetadata(
        code="AI002",
        family=RuleFamily.AI,
        title="Formulaic LLM Contrast Cadence",
        default_severity=Severity.WARNING,
        summary="Flags repetitive 'not just X, but Y' / 'it is not about X, it is about Y' AI cadence.",
        rationale=(
            "Synthetic prose overuses staged binary contrasts to sound profound; Standard PhEng "
            "reads more naturally with explicit additive or causal framing."
        ),
        linguistic_basis="Discourse analysis of AI-generated vs. ICE-PHI expository prose.",
        agent_directive=(
            "Rewrite the staged contrast using straightforward coordination or an explicit "
            "reason/context clause."
        ),
        examples_bad=("It's not about speed—it's about trust.",),
        examples_good=("Speed matters, but consistent reliability builds long-term trust.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for pattern, suggestions in _RHETORICAL_CONTRAST_RE:
            for match in pattern.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message="Formulaic AI rhetorical contrast structure detected.",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


class AI003BritishSpellingRule(Rule):
    metadata = RuleMetadata(
        code="AI003",
        family=RuleFamily.AI,
        title="British/Commonwealth Orthography Drift",
        default_severity=Severity.ERROR,
        summary="Enforces American-based orthography used in Standard Philippine English.",
        rationale=(
            "Standard Philippine English follows American spelling conventions (-or, -ize, -er, "
            "program, defense). British forms clash with Philippine educational and institutional norms."
        ),
        linguistic_basis="Philippine English orthographic standard (Bautista; ICE-PHI corpus).",
        agent_directive="Convert the British/Commonwealth spelling to Standard Philippine English (US-aligned) orthography.",
        examples_bad=("Please organise the colour palette for the programme.",),
        examples_good=("Please organize the color palette for the program.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_BRITISH_PATTERNS,
            message_template="Non-PhEng British/Commonwealth spelling '{matched}' detected.",
        )


class AI004EmDashDensityRule(Rule):
    metadata = RuleMetadata(
        code="AI004",
        family=RuleFamily.AI,
        title="Excessive Em-Dash Cadence",
        default_severity=Severity.WARNING,
        summary="Flags heavy em-dash interruption density typical of Western AI prose.",
        rationale=(
            "Overusing em-dashes creates choppy, breathless parenthetical pacing instead of "
            "well-subordinated Philippine English clauses."
        ),
        linguistic_basis="Punctuation and clause-integration norms in Standard Philippine English.",
        agent_directive=(
            "Replace excess em-dashes with commas, relative clauses, or explicit conjunctions "
            "so clause relationships remain clear."
        ),
        examples_bad=("The system—while fast—often fails—especially under load—when misconfigured.",),
        examples_good=("Although the system is fast, it can fail under heavy load when misconfigured.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        total_words = sum(s.word_count for s in doc.sentences)
        if total_words < 10:
            return []
        matches = list(_EM_DASH_RE.finditer(doc.masked_text))
        density = (len(matches) / total_words) * 100.0
        if len(matches) >= 3 and density > profile.max_em_dash_per_100_words:
            first = matches[0]
            return [
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=first.start(),
                    end=first.end(),
                    message=(
                        f"Excessive em-dash density ({len(matches)} occurrences across {total_words} words; "
                        f"{density:.1f} per 100 words)."
                    ),
                    matched_text=doc.raw_text[first.start() : first.end()],
                    suggestions=("Convert parenthetical em-dashes into subordinate clauses or commas.",),
                )
            ]
        return []


RULES: tuple[Rule, ...] = (
    AI001ClicheDetoxRule(),
    AI002RhetoricalContrastRule(),
    AI003BritishSpellingRule(),
    AI004EmDashDensityRule(),
)
