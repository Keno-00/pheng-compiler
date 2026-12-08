"""Discourse & structural cadence rules (DISC001, DISC003-DISC008)."""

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
    r"as\s+a\s+result|for\s+this\s+reason|to\s+clarify|in\s+the\s+meantime|overall|"
    r"accordingly|hence|thus|subsequently|otherwise|instead)\b",
    re.IGNORECASE,
)

_OPENING_SIGNPOST_RE = re.compile(
    r"^(?:first(?:ly)?|second(?:ly)?|third(?:ly)?|finally|moreover|furthermore|"
    r"however|nevertheless|meanwhile|consequently|therefore|additionally|specifically|"
    r"in\s+addition|in\s+contrast|in\s+summary|on\s+the\s+other\s+hand|for\s+example|"
    r"as\s+a\s+result|for\s+this\s+reason|to\s+clarify|in\s+the\s+meantime|overall|"
    r"accordingly|hence|thus|subsequently|otherwise|instead|next|then|earlier|afterward)\b",
    re.IGNORECASE,
)

_BOLD_LEAD_BULLET_RE = re.compile(r"^\*\*[^*\n]{2,50}?(?:[:\-–—]\*\*|\*\*\s*[:\-–—])")

_SENT_INITIAL_SO_RE = re.compile(
    r"^So(?:\s*,|\s+(?!far\b|long\b|much\b|many\b|few\b|that\b|as\b)[A-Za-z]+)",
)
_COORD_RESULTATIVE_SO_RE = re.compile(
    r",\s+(so)\s+(?!that\b|as\s+to\b|much\b|many\b|far\b|few\b|long\b|well\b|often\b|little\b)"
    r"(?:the|a|an|this|that|these|those|it|they|we|he|she|there|our|their|its|most|all|many|some|each|every|[A-Z][a-z]+)\b",
    re.IGNORECASE,
)

# Structural LLM "Trailing Benefit Tail" patterns (Dense and Disconnected, 2026; Shaib et al., COLM 2026):
# post-verbal participial appendages ("while allowing...", ", enabling...", "thereby ...")
# and unasked-for benefit clauses ("...so [teams] can [verb] faster", "...before deadlines slip").
_TRAILING_PARTICIPIAL_BENEFIT_RE = re.compile(
    r"(?:,\s+(?:allowing|enabling|ensuring|helping|empowering|fostering|boosting|maximizing|"
    r"minimizing|streamlining|eliminating|enhancing|strengthening|transforming|unlocking|"
    r"augmenting|driving|delivering|bridging|paving)\b"
    r"|\bwhile\s+(?:allowing|enabling|ensuring|helping|providing|delivering|driving|creating|"
    r"maintaining|preserving|reducing|improving|building|keeping)\b"
    r"|\bthereby\s+[a-z]{4,}ing\b)"
    r"[^.!?\n]{3,90}[.!?]?",
    re.IGNORECASE,
)

_TRAILING_SO_BENEFIT_RE = re.compile(
    r"(?:,?\s+\bso\s+(?:that\s+)?(?:[a-z]+\s+){1,3}(?:can|could|may)\s+[a-z]+(?:\s+[a-z]+){0,3}\s+"
    r"(?:faster|better|easier|more\s+(?:easily|quickly|effectively|efficiently|reliably)|"
    r"smoothly|seamlessly|effortlessly|confidently|safely|effectively|efficiently)"
    r"|,?\s+\bso\s+(?!that\b)(?:[a-z]+\s+){0,2}"
    r"(?:teams?|users?|engineers?|developers?|readers?|writers?|students?|clients?|"
    r"organizations?|companies?|businesses?|leaders?|managers?|staff|people|everyone)\s+"
    r"(?:can|could|may)\s+[a-z]+(?:\s+[a-z]+){0,5})\s*[.!?]?",
    re.IGNORECASE,
)

_DRAMATIC_VERB_ENDING_RE = re.compile(
    r"\bbefore\s+(?:deadlines|schedules|timelines|costs|issues|problems|errors|bugs|risks|bottlenecks)\s+"
    r"(?:slip|escalate|compound|spiral|balloon|snowball|pile\s+up)\b",
    re.IGNORECASE,
)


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
            "Before issuing imperative steps, please add a brief one-sentence contextual or courteous framing lead-in."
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
            if doc.blocks[s.block_index].kind not in {"heading", "table_row"}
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
            "Please add explicit logical transitions between paragraphs to clarify sequence, contrast, or causality."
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
            "Kindly synthesize consecutive bullet points into tighter grouped prose or reduce the list to essential points."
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


class DISC005ParatacticFlatnessRule(Rule):
    metadata = RuleMetadata(
        code="DISC005",
        family=RuleFamily.DISC,
        title="Clipped Paratactic Sentence Flatness",
        default_severity=Severity.WARNING,
        summary=(
            "Flags runs of 3+ consecutive short, single-clause sentences lacking explicit "
            "subordination or logical transitions."
        ),
        rationale=(
            "Empirical 2026 style studies and ICE-PHI comparisons show that educated Philippine English "
            "relies on explicit conjunctive transitions and subordinate clause integration rather than "
            "clipped, unlinked micro-sentences."
        ),
        linguistic_basis="Inter-sentence cohesion and clause integration in ICE-PHI vs. clipped LLM prose.",
        agent_directive=(
            "Please combine consecutive clipped sentences through explicit subordination (`because`, `while`, `so that`) "
            "or link them with clear transitions (`however`, `in addition`, `consequently`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026).",
        ),
        examples_bad=("The check ran cleanly. It updated the log. The report is ready.",),
        examples_good=("After the check ran cleanly and updated the log, the report is now ready.",),
    )

    def _is_clipped_sentence(self, sent, max_words: int = 12) -> bool:
        return (
            sent.word_count <= max_words
            and len(sent.clauses) == 1
            and not sent.is_question
            and not _OPENING_SIGNPOST_RE.match(sent.text)
        )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []

        # 1. Intra-paragraph clipped runs (3+ short unlinked sentences)
        for block in doc.blocks:
            if block.kind != "paragraph" or len(block.sentences) < 3:
                continue
            run: list = []
            for sent in [*block.sentences, None]:
                if sent is not None and self._is_clipped_sentence(sent, max_words=12):
                    run.append(sent)
                else:
                    if len(run) >= 3:
                        diagnostics.append(self._emit(doc, severity, run))
                    run = []

        # 2. Inter-paragraph micro-paragraph stacks (4+ consecutive 1-sentence short paragraphs)
        para_run: list = []
        for block in [*doc.blocks, None]:
            is_micro_para = (
                block is not None
                and block.kind == "paragraph"
                and len(block.sentences) == 1
                and self._is_clipped_sentence(block.sentences[0], max_words=14)
            )
            if is_micro_para and block is not None:
                para_run.append(block.sentences[0])
            else:
                if len(para_run) >= 4:
                    diagnostics.append(self._emit(doc, severity, para_run))
                para_run = []

        return diagnostics

    def _emit(self, doc: ProseDocument, severity: Severity, run: list) -> Diagnostic:
        return self.make_diagnostic(
            doc=doc,
            severity=severity,
            start=run[0].start,
            end=run[-1].end,
            message=(
                f"Clipped paratactic sequence of {len(run)} consecutive unlinked short sentences "
                "lacks subordination or transition markers."
            ),
            matched_text=doc.raw_text[run[0].start : run[-1].end],
            suggestions=("Combine related sentences with subordination or add explicit PhEng transitions.",),
        )


class DISC006ColloquialResultativeSoRule(Rule):
    metadata = RuleMetadata(
        code="DISC006",
        family=RuleFamily.DISC,
        title="Colloquial Resultative 'so' in Formal/Academic Prose",
        default_severity=Severity.WARNING,
        summary=(
            "Flags spoken-register resultative ', so' or sentence-initial 'So,' in formal and academic "
            "registers, guiding toward explicit PhEng signposts ('thus', 'therefore', 'consequently')."
        ),
        rationale=(
            "Tagalog separates resultative conjunction ('kaya'/'samakatuwid') from degree intensification "
            "('sobra'/'napaka-'), whereas English 'so' overloads both roles. Corpus studies of Philippine "
            "academic writing confirm that formal Standard PhEng favors explicit conjunctive signposts "
            "('thus', 'therefore', 'consequently') over colloquial coordinating 'so'."
        ),
        linguistic_basis=(
            "Register-based connector stratification in Philippine academic writing and contrastive "
            "Tagalog-English causal-resultative mapping."
        ),
        agent_directive=(
            "In formal and academic prose, kindly replace colloquial resultative `so` with an explicit "
            "logical signpost such as `thus`, `therefore`, or `consequently`."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing.",
            "Hyland, K., & Jiang, F. (2017). Is academic writing becoming more informal? English for Specific Purposes, 45, 40-51.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
            "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
        ),
        examples_bad=("The data were incomplete, so the panel postponed the review.",),
        examples_good=("The data were incomplete; thus, the panel postponed the review.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            init_m = _SENT_INITIAL_SO_RE.match(sent_masked)
            if init_m:
                abs_start = sent.start + init_m.start()
                abs_end = abs_start + 2
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message="Sentence-initial colloquial 'So' weakens formal/academic register.",
                        matched_text=doc.raw_text[abs_start:abs_end],
                        suggestions=("Thus,", "Therefore,", "Consequently,"),
                    )
                )
            for m in _COORD_RESULTATIVE_SO_RE.finditer(sent_masked):
                abs_start = sent.start + m.start(1)
                abs_end = sent.start + m.end(1)
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message=(
                            "Colloquial resultative ', so' in formal/academic prose; "
                            "prefer an explicit logical signpost."
                        ),
                        matched_text=doc.raw_text[abs_start:abs_end],
                        suggestions=("; thus,", "; therefore,", "; consequently,"),
                    )
                )
        return diagnostics


class DISC007MomentumDecayRule(Rule):
    metadata = RuleMetadata(
        code="DISC007",
        family=RuleFamily.DISC,
        title="Register Momentum Decay Across Long Prose",
        default_severity=Severity.WARNING,
        summary=(
            "Flags multi-paragraph drafts (4+ substantive paragraphs) that open cleanly in Standard "
            "PhEng but drift back into RLHF slop or non-standard errors in the second half."
        ),
        rationale=(
            "Instruction-tuned LLMs frequently honor style constraints in opening paragraphs before "
            "regressing toward default Western AI cadences or grammatical lapses as context length grows. "
            "Comparing opening-half versus tail-half diagnostic density enforces steady register momentum."
        ),
        linguistic_basis="Long-context register stability and discourse consistency in extended Standard PhEng prose.",
        agent_directive=(
            "Your opening paragraphs stayed aligned with Standard PhEng, while the later paragraphs "
            "drifted; please revise the second half to maintain consistent register and clarity."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026).",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("Clean PhEng paragraphs 1-2 followed by AI clichés and calques in paragraphs 3-4.",),
        examples_good=("Consistent Standard PhEng register, transitions, and clarity from opening through conclusion.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        # Evaluated by PhengCompiler.compile() once paragraph-level diagnostics are collected.
        return []

    def evaluate_momentum(
        self,
        doc: ProseDocument,
        diagnostics: list[Diagnostic],
        severity: Severity | None,
    ) -> tuple[dict[str, object], list[Diagnostic]]:
        """Compare opening-half vs tail-half diagnostic density across 4+ substantive paragraphs."""
        body_paras = [b for b in doc.blocks if b.kind == "paragraph" and len(b.text.split()) >= 12]
        if len(body_paras) < 4:
            return (
                {
                    "opening_paragraphs": len(body_paras),
                    "tail_paragraphs": 0,
                    "opening_issues": 0,
                    "tail_issues": 0,
                    "tail_drift_detected": False,
                },
                [],
            )

        mid = len(body_paras) // 2
        opening_paras = body_paras[:mid]
        tail_paras = body_paras[mid:]
        opening_end = opening_paras[-1].end
        tail_start = tail_paras[0].start

        scoped = [
            d
            for d in diagnostics
            if d.severity in {Severity.ERROR, Severity.WARNING}
            and d.code not in {"DISC003", "DISC007", "PRAG004"}
        ]
        opening_diags = [d for d in scoped if d.span.start <= opening_end]
        tail_diags = [d for d in scoped if d.span.start >= tail_start]

        opening_count = len(opening_diags)
        tail_count = len(tail_diags)
        tail_drift = (opening_count == 0 and tail_count >= 2) or (
            opening_count > 0 and tail_count >= 3 and tail_count >= opening_count * 2.5
        )
        summary: dict[str, object] = {
            "opening_paragraphs": len(opening_paras),
            "tail_paragraphs": len(tail_paras),
            "opening_issues": opening_count,
            "tail_issues": tail_count,
            "tail_drift_detected": tail_drift,
        }
        if not tail_drift or severity is None:
            return summary, []

        first_tail = tail_diags[0]
        anchor_para = next((p for p in tail_paras if p.start <= first_tail.span.start <= p.end), tail_paras[0])
        diag = self.make_diagnostic(
            doc=doc,
            severity=severity,
            start=anchor_para.start,
            end=min(anchor_para.end, anchor_para.start + 80),
            message=(
                f"Register momentum decay: opening half had {opening_count} issue(s), "
                f"while the tail half accumulated {tail_count} issue(s)."
            ),
            matched_text=anchor_para.text[:80],
            suggestions=(
                "Redraft the second half of the document to match the Standard PhEng discipline of the opening paragraphs.",
            ),
        )
        return summary, [diag]


class DISC008TrailingBenefitTailRule(Rule):
    metadata = RuleMetadata(
        code="DISC008",
        family=RuleFamily.DISC,
        title="LLM Trailing Benefit Appendage & Weak Verb Ending",
        default_severity=Severity.WARNING,
        summary=(
            "Flags synthetic LLM right-branching benefit tails ('while allowing...', ', enabling...', "
            "'...so teams can publish faster', '...before deadlines slip') and guides toward "
            "concise Philippine English nominal end-weight."
        ),
        rationale=(
            "Empirical analyses of instruction-tuned LLM prose (Dense and Disconnected, 2026; Shaib et al., 2026) "
            "identify post-verbal participial appendages ('while allowing...', ', enabling...') and trailing "
            "'so [teams] can [verb] faster' payoff clauses as primary syntactic markers of AI voice. "
            "By contrast, educated Standard Philippine English prose favors concrete nominal end-weight "
            "('for faster publication', 'ahead of project deadlines') rather than breathless verb-clause tails."
        ),
        linguistic_basis=(
            "Post-verbal participial appendage density in LLM corpora vs. nominal end-weight in "
            "ICE-PHI and Philippine institutional prose."
        ),
        agent_directive=(
            "Please remove the trailing AI benefit appendage (`while allowing...`, `, enabling...`, "
            "`so teams can...`) and end the sentence cleanly on a concrete noun phrase or stop at the core fact."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026).",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=(
            "Create+ drafts media pitches inside one shared workspace so communications teams can publish faster.",
            "Regular check-ins build trust across time zones while allowing engineers to surface blockers before deadlines slip.",
        ),
        examples_good=(
            "Create+ drafts media pitches in one shared workspace for faster publication.",
            "Regular check-ins build trust across time zones and give engineers a direct channel for early issue reports.",
        ),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            occupied: list[tuple[int, int]] = []
            for pattern, msg, sugg in (
                (
                    _TRAILING_PARTICIPIAL_BENEFIT_RE,
                    "Synthetic LLM trailing participial benefit appendage detected.",
                    "Stop at the concrete fact or rephrase with a concrete noun phrase ('for early issue reports').",
                ),
                (
                    _TRAILING_SO_BENEFIT_RE,
                    "Synthetic LLM trailing 'so [X] can [verb]' benefit clause detected.",
                    "Drop the trailing benefit clause or condense it into a concise nominal phrase ('for faster publication').",
                ),
                (
                    _DRAMATIC_VERB_ENDING_RE,
                    "Corporate-blog verb-ending cadence ('before deadlines slip') detected.",
                    "Land the sentence on a concrete noun phrase ('ahead of project deadlines').",
                ),
            ):
                for m in pattern.finditer(sent_masked):
                    s, e = sent.start + m.start(), sent.start + m.end()
                    if any(not (e <= os or s >= oe) for os, oe in occupied):
                        continue
                    occupied.append((s, e))
                    matched = doc.raw_text[s:e].strip()
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=s,
                            end=e,
                            message=msg,
                            matched_text=matched,
                            suggestions=(sugg,),
                        )
                    )
        return diagnostics


RULES: tuple[Rule, ...] = (
    DISC001ImperativeWallRule(),
    DISC003SignpostingRule(),
    DISC004BulletBloatRule(),
    DISC005ParatacticFlatnessRule(),
    DISC006ColloquialResultativeSoRule(),
    DISC007MomentumDecayRule(),
    DISC008TrailingBenefitTailRule(),
)
