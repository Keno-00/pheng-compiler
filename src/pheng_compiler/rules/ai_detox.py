"""AI-prose detox rules (AI001-AI003) with PhEng > AI-Slop precedence."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

# Under PhEng > AI-Slop precedence, legitimate formal PhEng metadiscourse frame markers
# (e.g., "it is important to note that", "it is worth noting that") are excluded here.
_CLICHE_MAP: dict[str, tuple[str, ...]] = {
    "delve into": ("examine", "look closely at", "review"),
    "delving into": ("examining", "reviewing"),
    "rich tapestry": ("varied background", "broad mix", "complex reality"),
    "in today's fast-paced world": ("at present", "today", "in current practice"),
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
}
_BRITISH_PATTERNS = compile_phrase_patterns(_BRITISH_SPELLING_MAP)


class AI001ClicheDetoxRule(Rule):
    metadata = RuleMetadata(
        code="AI001",
        family=RuleFamily.AI,
        title="Generic Western LLM Cliché",
        default_severity=Severity.ERROR,
        summary="Flags empirically overrepresented LLM stock clichés while preserving PhEng frame markers.",
        rationale=(
            "RLHF-aligned LLMs massively overproduce synthetic Anglo-American stock phrases. "
            "Under PhEng > AI-Slop precedence, formal Philippine English metadiscourse markers "
            "such as 'it is important to note that' remain permitted."
        ),
        linguistic_basis=(
            "Empirical LLM lexical-slop studies (2025-2026) filtered against ICE-PHI and "
            "Philippine metadiscourse research."
        ),
        agent_directive=(
            "Replace the flagged LLM stock phrase with plain, specific Standard Philippine English "
            "that states the idea directly."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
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
        summary="Flags repetitive 'not just X, but Y' / 'it is not about X, it is about Y' AI scaffolding.",
        rationale=(
            "2026 empirical analyses of instruction-tuned LLM prose show rigid, repetitive rhetorical "
            "scaffolding and symmetrical negative parallelisms that flatten natural expository variation."
        ),
        linguistic_basis="2026 comparative LLM vs. human discourse scaffolding analyses.",
        agent_directive=(
            "Rewrite the staged contrast using straightforward coordination or an explicit "
            "reason/context clause."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026).",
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
        linguistic_basis="Philippine English orthographic standard documented in ICE-PHI.",
        agent_directive="Convert the British/Commonwealth spelling to Standard Philippine English (US-aligned) orthography.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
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


RULES: tuple[Rule, ...] = (
    AI001ClicheDetoxRule(),
    AI002RhetoricalContrastRule(),
    AI003BritishSpellingRule(),
)
