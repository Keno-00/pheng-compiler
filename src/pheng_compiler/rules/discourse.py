"""Discourse & structural cadence rules (DISC001-DISC004)."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, RuleFamily, RuleMetadata, Severity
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


class DISC002CadenceRhythmRule(Rule):
    metadata = RuleMetadata(
        code="DISC002",
        family=RuleFamily.DISC,
        title="Choppy Staccato or Run-On Cadence",
        default_severity=Severity.WARNING,
        summary="Flags monotonous short-sentence bursts (4+ <7 words) or dense run-on walls (>48 words).",
        rationale=(
            "LinkedIn-style staccato fragments feel unnatural in educated Philippine English, while "
            "unbroken 50-word sentences bury topic-comment relations."
        ),
        linguistic_basis="Sentence-length rhythm and clause integration in Standard Philippine English.",
        agent_directive=(
            "Vary sentence cadence: combine consecutive tiny fragments with clear transitions, "
            "or split overly long walls into topic-fronted sentences."
        ),
        examples_bad=("It works. Try it now. See the difference. Trust the process.",),
        examples_good=("The approach works reliably in practice, so it is worth testing on a sample case first.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        para_sents = [
            s
            for s in doc.sentences
            if doc.blocks[s.block_index].kind == "paragraph"
        ]

        # 1. Detect choppy staccato runs
        run: list = []
        for sent in para_sents:
            if sent.word_count < 7 and not sent.is_question:
                run.append(sent)
            else:
                if len(run) >= profile.max_choppy_run:
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=run[0].start,
                            end=run[-1].end,
                            message=(
                                f"Monotonous staccato burst of {len(run)} consecutive short sentences "
                                "(under 7 words each)."
                            ),
                            matched_text=doc.raw_text[run[0].start : run[-1].end],
                            suggestions=("Combine closely related fragments using explicit logical connectors.",),
                        )
                    )
                run = []
        if len(run) >= profile.max_choppy_run:
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=run[0].start,
                    end=run[-1].end,
                    message=(
                        f"Monotonous staccato burst of {len(run)} consecutive short sentences "
                        "(under 7 words each)."
                    ),
                    matched_text=doc.raw_text[run[0].start : run[-1].end],
                    suggestions=("Combine closely related fragments using explicit logical connectors.",),
                )
            )

        # 2. Detect dense run-on walls (> 48 words in a single paragraph sentence)
        for sent in para_sents:
            if sent.word_count > 48:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message=f"Overly dense run-on sentence ({sent.word_count} words).",
                        matched_text=sent.text[:90] + ("..." if len(sent.text) > 90 else ""),
                        suggestions=("Split into two well-linked sentences with the context fronted.",),
                    )
                )

        return diagnostics


class DISC003SignpostingRule(Rule):
    metadata = RuleMetadata(
        code="DISC003",
        family=RuleFamily.DISC,
        title="Missing Discourse Signposting in Multi-Paragraph Prose",
        default_severity=Severity.INFO,
        summary="Advises adding explicit logical transitions across 3+ substantive paragraphs.",
        rationale=(
            "Educated Philippine English exposition values explicit discourse signposting "
            "('however', 'meanwhile', 'consequently', 'in addition') to keep multi-paragraph arguments cohesive."
        ),
        linguistic_basis="Cohesion and conjunction patterns in ICE-PHI written and formal registers.",
        agent_directive=(
            "Add explicit logical transitions between paragraphs to clarify sequence, contrast, or causality."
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
            "Generative models default to endless '**Label**: sentence' bullet lists instead of "
            "synthesizing priorities in coherent Philippine English prose."
        ),
        linguistic_basis="Structural organization of advisory prose vs. LLM template formatting.",
        agent_directive=(
            "Synthesize consecutive bullet points into tighter grouped prose or reduce the list to key points."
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
    DISC002CadenceRhythmRule(),
    DISC003SignpostingRule(),
    DISC004BulletBloatRule(),
)
