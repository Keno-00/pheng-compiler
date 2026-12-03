"""Discourse & structural cadence rules (DISC001, DISC003, DISC004)."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule

_SIGNPOST_RE = re.compile(
    r"\b(?:first(?:ly)?|second(?:ly)?|third(?:ly)?|finally|moreover|furthermore|"
    r"however|nevertheless|meanwhile|consequently|therefore|additionally|specifically|"
    r"in\s+addition|in\s+contrast|in\s+summary|on\s+the\s+other\s+hand|for\s+example|"
    r"as\s+a\s+result|for\s+this\s+reason|to\s+clarify|in\s+the\s+meantime|overall)\b",
    re.IGNORECASE,
)

_BOLD_LEAD_BULLET_RE = re.compile(r"^\*\*[^*\n]{2,50}\*\*\s*[:\-—]")


class DISC001ImperativeWallRule(Rule):
    metadata = RuleMetadata(
        code="DISC001",
        family=RuleFamily.DISC,
        title="Abrupt Unframed Imperative Opening",
        default_severity=Severity.WARNING,
        summary="Flags responses that open immediately with a wall of unframed bare imperatives.",
        rationale=(
            "In Philippine English advisory discourse, jumping straight into bare command sentences "
            "without brief contextual framing feels brusque. Framing the purpose first preserves warmth and clarity."
        ),
        linguistic_basis="Philippine English interpersonal discourse framing (Gonzalez; Bautista).",
        agent_directive=(
            "Add a brief 1-sentence contextual or courteous framing lead-in before issuing imperative steps."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
        ),
        examples_bad=("Check the log. Restart the service. Verify the port.",),
        examples_good=("To isolate the issue, you may start with three quick checks. First, review the log.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        non_heading_sents = [
            s
            for s in doc.sentences
            if doc.blocks[s.block_index].kind != "heading"
        ]
        if len(non_heading_sents) < 2:
            return []

        first_two = non_heading_sents[:2]
        if all(s.is_imperative_opening for s in first_two):
            first = first_two[0]
            return [
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=first.start,
                    end=first.end,
                    message="Response opens with consecutive unframed imperatives.",
                    matched_text=first.text,
                    suggestions=("Open with a brief contextual framing sentence before listing actions.",),
                )
            ]
        return []


class DISC003SignpostingRule(Rule):
    metadata = RuleMetadata(
        code="DISC003",
        family=RuleFamily.DISC,
        title="Missing Discourse Signposting in Multi-Paragraph Prose",
        default_severity=Severity.INFO,
        summary="Advises adding explicit logical transitions across 3+ substantive paragraphs.",
        rationale=(
            "Corpus studies of ICE-PHI and Philippine research articles document strong preference "
            "for explicit interactive transition markers ('however', 'meanwhile', 'consequently', 'in addition') "
            "to keep multi-paragraph exposition cohesive."
        ),
        linguistic_basis="Interactive metadiscourse and conjunction norms in ICE-PHI and Philippine English research prose.",
        agent_directive=(
            "Add explicit logical transitions between paragraphs to clarify sequence, contrast, or causality."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("Para 1... Para 2... Para 3... (zero connective signposts)",),
        examples_good=("Para 1... In addition, Para 2... Consequently, Para 3...",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        paragraphs = [b for b in doc.blocks if b.kind == "paragraph" and len(b.text.split()) >= 12]
        if len(paragraphs) < 3:
            return []
        has_signpost = any(_SIGNPOST_RE.search(p.text) for p in paragraphs)
        if not has_signpost:
            target = paragraphs[1]
            return [
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=target.start,
                    end=min(target.end, target.start + 60),
                    message=(
                        f"Multi-paragraph explanation ({len(paragraphs)} paragraphs) lacks explicit "
                        "discourse signposting."
                    ),
                    matched_text=target.text[:60],
                    suggestions=(
                        "Introduce transitions such as 'In addition,', 'However,', 'Meanwhile,', or 'Consequently,'.",
                    ),
                )
            ]
        return []


class DISC004BulletBloatRule(Rule):
    metadata = RuleMetadata(
        code="DISC004",
        family=RuleFamily.DISC,
        title="Over-Fragmented AI Bullet Bloat",
        default_severity=Severity.WARNING,
        summary="Flags long streaks of '**Bold lead-in**: summary' AI list items without prose synthesis.",
        rationale=(
            "Empirical AI-slop taxonomies identify excessive lists-as-responses ('**Label**: summary' streaks) "
            "as a primary structural marker of low-cohesion synthetic LLM output."
        ),
        linguistic_basis="Structural AI-slop taxonomy (lists-as-responses) vs. synthesized prose.",
        agent_directive=(
            "Synthesize consecutive bullet points into tighter grouped prose or reduce the list to key points."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
        ),
        examples_bad=("- **Clarity**: ...\\n- **Speed**: ...\\n- **Trust**: ...\\n- **Scale**: ...\\n- **Cost**: ...",),
        examples_good=("Group the core trade-offs into a short synthesizing paragraph followed by at most 3 concise items.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        streak: list = []
        for block in doc.blocks:
            if block.kind == "list_item" and _BOLD_LEAD_BULLET_RE.match(block.text):
                streak.append(block)
            else:
                if len(streak) >= profile.max_bullet_streak:
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=streak[0].start,
                            end=streak[-1].end,
                            message=(
                                f"Over-fragmented AI list of {len(streak)} consecutive bold-lead bullet items."
                            ),
                            matched_text=streak[0].text[:60],
                            suggestions=("Consolidate related bullets into cohesive prose paragraphs.",),
                        )
                    )
                streak = []
        if len(streak) >= profile.max_bullet_streak:
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=streak[0].start,
                    end=streak[-1].end,
                    message=(
                        f"Over-fragmented AI list of {len(streak)} consecutive bold-lead bullet items."
                    ),
                    matched_text=streak[0].text[:60],
                    suggestions=("Consolidate related bullets into cohesive prose paragraphs.",),
                )
            )
        return diagnostics


RULES: tuple[Rule, ...] = (
    DISC001ImperativeWallRule(),
    DISC003SignpostingRule(),
    DISC004BulletBloatRule(),
)
