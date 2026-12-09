"""Discourse & structural cadence rules (DISC001, DISC003-DISC008)."""

from __future__ import annotations

import re

from pheng_compiler.discourse_ast import analyze_discourse
from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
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

# Token guards for AST-backed bare purpose/result 'so' (without 'that' or comma) in formal/academic prose.
_BARE_SO_PREV_SKIP: frozenset[str] = frozenset(
    {
        "or", "and", "if", "even", "not", "just", "do", "doing", "done", "did", "does",
        "am", "is", "are", "was", "were", "be", "been", "being", "become", "becomes",
        "became", "remain", "remains", "remained", "seem", "seems", "seemed", "appear",
        "appears", "appeared", "feel", "feels", "felt", "look", "looks", "looked",
        "sound", "sounds", "more", "less", "very", "too", "quite", "rather", "almost",
    }
)
_BARE_SO_NEXT_SKIP: frozenset[str] = frozenset(
    {
        "that", "as", "much", "many", "far", "few", "little", "long", "well", "often",
        "called", "high", "low", "large", "small", "great", "strong", "weak", "fast",
        "slow", "soon", "early", "late", "close", "clear", "important", "common",
    }
)

# Structural LLM "Trailing Benefit Tail" & compressed consequence-packing patterns
# (Markey, Brown, Laudenbach, & Kohler, 2024; Gamad et al., 2024; Shaib et al., 2026):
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

_TRAILING_WHICH_CONSEQUENCE_RE = re.compile(
    r",\s+which\s+(?:allows?|enables?|ensures?|helps?|leads?\s+to|results?\s+in|makes?|"
    r"creates?|drives?|boosts?|enhances?|streamlines?|empowers?|fosters?|protects?|preserves?)\b"
    r"[^.!?\n]{3,95}[.!?]?",
    re.IGNORECASE,
)

_DRAMATIC_VERB_ENDING_RE = re.compile(
    r"\bbefore\s+(?:deadlines|schedules|timelines|costs|issues|problems|errors|bugs|risks|bottlenecks)\s+"
    r"(?:slip|escalate|compound|spiral|balloon|snowball|pile\s+up)\b",
    re.IGNORECASE,
)

# Structural DepEd / Biber & Gray (2010) / Markey et al. (2024) compression & cargo-dump detectors (DISC009).
_PARENTHETICAL_SPAN_RE = re.compile(r"\(([^()\n]{6,260})\)")
_CITATION_LIKE_RE = re.compile(
    r"(?:\b(?:19|20)\d{2}\b|\bet\s+al\.|\bpp?\.\s*\d|\bRA\s+\d|\bBP\s+Blg|\bUTC[+-]\d|\bPHT\b)",
    re.IGNORECASE,
)
_HYPHEN_COMPOUND_RE = re.compile(r"\b[a-z]{2,}(?:-[a-z]{2,}){1,2}\b", re.IGNORECASE)
_LEXICALIZED_HYPHEN_PREFIXES: tuple[str, ...] = (
    "non-", "co-", "re-", "pre-", "post-", "sub-", "mid-", "semi-", "ex-", "e-",
    "multi-", "two-", "three-", "four-", "per-", "max-", "min-", "first-", "second-",
    "cross-", "anti-", "self-", "single-", "double-", "open-", "high-", "low-",
)
_LEXICALIZED_HYPHEN_EXACT: frozenset[str] = frozenset(
    {
        "academic-intl", "pheng-compiler", "ice-phi", "cd-roms", "utf-8", "utc-8",
        "full-time", "part-time", "long-term", "short-term", "well-known", "well-written",
        "in-person", "on-campus", "off-campus", "follow-up", "one-shot", "quasi-experimental",
        "mixed-method", "supply-side", "data-dependent", "real-time", "up-to-date",
        "face-to-face", "end-to-end", "step-by-step", "decision-making", "problem-solving",
        "trade-off", "trade-offs", "mid-sentence", "peer-reviewed", "english-speaking",
        "filipino-english", "gate-level", "bit-level", "word-level", "sentence-level",
    }
)
# Compressed participial/adjectival pre-modifier suffixes typical of dense AI-academic stacking.
_COMPRESSED_MODIFIER_SUFFIXES: tuple[str, ...] = (
    "-aware", "-backed", "-calibrated", "-driven", "-aligned", "-oriented", "-focused",
    "-style", "-powered", "-enabled", "-tuned", "-centric", "-specific", "-ready",
    "-verified", "-guided", "-dependency", "-first", "-grade", "-free", "-native",
    "-overrepresented", "-parallelism",
)
# Enumeration ending in ", and <item>" immediately followed by a second independent clause ", and <clause>".
_OVERLOADED_ENUM_TAIL_RE = re.compile(
    r"(?:,\s+[^\s,.;:!?\n][^,.;:!?\n]{0,34}){2,},\s+and\s+[^\s,.;:!?\n][^,.;:!?\n]{0,34}(,\s+and\s+[^.!?\n]{12,})",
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
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="KS2-G4-G6 & SHS Oral Comm: Contextual Lead-In & Transactional Framing",
        deped_goal="Provide brief contextual framing before issuing consecutive imperative instructions.",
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
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS3-G8-Q1: Signals of Coherence & Job-Tagged Transition Discipline",
        deped_goal="Connect multi-paragraph prose with varied, job-accurate transitions while avoiding duplicate back-to-back markers.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        paragraphs = [b for b in doc.blocks if b.kind == "paragraph" and len(b.text.split()) >= 12]
        if len(paragraphs) >= 3:
            has_signpost = any(_SIGNPOST_RE.search(p.text) for p in paragraphs)
            if not has_signpost:
                target = paragraphs[1]
                diagnostics.append(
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
                )

        discourse = doc.discourse if doc.discourse is not None else analyze_discourse(doc)
        for dup_start, dup_end, marker in discourse.duplicate_adjacent_transitions:
            matched = doc.raw_text[dup_start:dup_end]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=dup_start,
                    end=dup_end,
                    message=(
                        f"Duplicate back-to-back transition '{marker}' weakens DepEd transition-role variety."
                    ),
                    matched_text=matched,
                    suggestions=(
                        "Replace the repeated transition with a distinct marker ('Furthermore,', 'Moreover,') or start a new sub-topic bare.",
                    ),
                )
            )
        return diagnostics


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
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="SHS RWS Q1: Organization & Connected Discourse Synthesis",
        deped_goal="Synthesize related points into cohesive paragraphs rather than over-fragmented bold-lead bullet streaks.",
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
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
        ),
        examples_bad=("The check ran cleanly. It updated the log. The report is ready.",),
        examples_good=("After the check ran cleanly and updated the log, the report is now ready.",),
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS2-G4-G6: Sentence Combining, Subordination & Logical Cohesion",
        deped_goal="Combine clipped single-clause sentences through subordination or explicit transitions.",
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
        title="Colloquial Resultative or Bare Purpose 'so' in Formal/Academic Prose",
        default_severity=Severity.WARNING,
        summary=(
            "Flags spoken-register resultative ', so', sentence-initial 'So,', and bare clausal purpose "
            "'so <clause>' (without 'that') in formal and academic registers, guiding toward paced "
            "explicit consequence sentences ('Consequently,', 'Thus,', 'Therefore,')."
        ),
        rationale=(
            "Tagalog separates resultative ('kaya'/'samakatuwid') and purpose ('upang'/'para') markers "
            "from degree intensification ('sobra'/'napaka-'), whereas English 'so' overloads all three. "
            "Corpus studies of Philippine academic prose (Gamad et al., 2024; Gustilo et al., 2018/2019) "
            "confirm that formal Standard PhEng favors explicit paced consequence transitions "
            "('Consequently,', 'Thus,', 'Therefore,') or full 'so that' over bare colloquial 'so'."
        ),
        linguistic_basis=(
            "Register-based connector stratification in Philippine academic writing, Hyland (2005) "
            "interactive transitions, and contrastive Tagalog-English causal-resultative mapping."
        ),
        agent_directive=(
            "In formal and academic prose, kindly replace colloquial or bare clausal `so` with a paced "
            "consequence sentence (`Consequently,`, `Thus,`, `Therefore,`) or explicit `so that`."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing.",
            "Hyland, K. (2005). Metadiscourse: Exploring Interaction in Writing. Continuum.",
            "Hyland, K., & Jiang, F. (2017). Is academic writing becoming more informal? English for Specific Purposes, 45, 40-51.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
            "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
        ),
        examples_bad=(
            "The data were incomplete, so the panel postponed the review.",
            "Findings override heuristics so formal markers remain protected.",
        ),
        examples_good=(
            "The data were incomplete. Consequently, the panel postponed the review.",
            "Findings override heuristics. Consequently, formal markers remain protected.",
        ),
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS3-G7-G8 & SHS EAPP: Paced Cause-and-Effect Cohesion",
        deped_goal="Separate causes and consequences cleanly using paced signposts ('Consequently,', 'Thus,') or explicit 'so that'.",
    )

    def _find_bare_clausal_so_spans(self, sent) -> list[tuple[int, int]]:
        """Use parsed sentence tokens to locate bare clausal 'so <NP> <verb>' without 'that' or comma."""
        spans: list[tuple[int, int]] = []
        toks = sent.tokens
        n = len(toks)
        for i, tok in enumerate(toks):
            if tok.lower != "so" or i == 0 or i >= n - 2:
                continue
            prev_tok = toks[i - 1]
            if prev_tok.text in {",", ";", ":", "(", "\"", "'", "“", "‘"}:
                continue
            if prev_tok.lower in _BARE_SO_PREV_SKIP:
                continue
            nxt_tok = toks[i + 1]
            if not nxt_tok.text[0].isalpha() or nxt_tok.lower in _BARE_SO_NEXT_SKIP:
                continue
            look_near = [t.lower for t in toks[i + 1 : min(n, i + 5)]]
            if "that" in look_near:
                continue
            paren_depth = 0
            has_clause_verb = False
            subject_tokens = 0
            for t in toks[i + 1 :]:
                if t.text == "(":
                    paren_depth += 1
                    continue
                if t.text == ")":
                    paren_depth = max(0, paren_depth - 1)
                    continue
                if paren_depth > 0:
                    continue
                if t.text in {".", "!", "?", ";"}:
                    break
                if t.pos_hint in {"MODAL", "AUX", "VBP", "VBD"} and subject_tokens >= 1:
                    has_clause_verb = True
                    break
                if t.text[0].isalpha():
                    subject_tokens += 1
            if has_clause_verb:
                spans.append((tok.start, tok.end))
        return spans

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            seen_starts: set[int] = set()
            init_m = _SENT_INITIAL_SO_RE.match(sent_masked)
            if init_m:
                abs_start = sent.start + init_m.start()
                abs_end = abs_start + 2
                seen_starts.add(abs_start)
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message="Sentence-initial colloquial 'So' weakens formal/academic register.",
                        matched_text=doc.raw_text[abs_start:abs_end],
                        suggestions=("Consequently,", "Thus,", "Therefore,"),
                    )
                )
            for m in _COORD_RESULTATIVE_SO_RE.finditer(sent_masked):
                abs_start = sent.start + m.start(1)
                abs_end = sent.start + m.end(1)
                seen_starts.add(abs_start)
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message=(
                            "Colloquial resultative ', so' in formal/academic prose; "
                            "break into a paced consequence sentence or explicit signpost."
                        ),
                        matched_text=doc.raw_text[abs_start:abs_end],
                        suggestions=(". Consequently,", "; thus,", "; therefore,"),
                    )
                )
            for abs_start, abs_end in self._find_bare_clausal_so_spans(sent):
                if abs_start in seen_starts:
                    continue
                seen_starts.add(abs_start)
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message=(
                            "Bare clausal 'so' (without 'that') compresses cause and effect informally; "
                            "split into a paced consequence sentence or use explicit 'so that'."
                        ),
                        matched_text=doc.raw_text[abs_start:abs_end],
                        suggestions=(". Consequently,", ". Therefore,", "so that"),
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
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("Clean PhEng paragraphs 1-2 followed by AI clichés and calques in paragraphs 3-4.",),
        examples_good=("Consistent Standard PhEng register, transitions, and clarity from opening through conclusion.",),
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="SHS RWS: Multi-Paragraph Structural Discipline & Register Stability",
        deped_goal="Sustain consistent Standard Philippine English organization and clarity from opening through conclusion.",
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
        title="Compressed LLM Trailing Payoff Clause (Unpaced Consequence)",
        default_severity=Severity.WARNING,
        summary=(
            "Flags compressed right-branching LLM payoff tails ('while allowing...', ', enabling...', "
            "'...so teams can publish faster', 'before deadlines slip', and long ', which allows/enables...' "
            "tack-ons), guiding toward paced consequence sentences ('Consequently,', 'Thus,', 'Therefore,') "
            "or concrete Philippine English nominal end-weight."
        ),
        rationale=(
            "Markey, Brown, Laudenbach, and Kohler (2024) demonstrate via Biber multidimensional analysis "
            "that ChatGPT prose overproduces compressed non-finite '-ing' and trailing subordinate clauses "
            "that read as dialogically closed and fluffy. Meanwhile, Gamad et al. (2024) and Hyland (2005) "
            "document a strong Philippine English preference for explicit interactive transitions "
            "('Consequently,', 'Therefore,', 'Thus,') that pace cause and effect cleanly across sentences."
        ),
        linguistic_basis=(
            "Biber MD participial-compression findings in LLM text vs. explicit interactive consequence "
            "transitions and nominal end-weight in Philippine English prose."
        ),
        agent_directive=(
            "Please split the compressed trailing payoff clause (`while allowing...`, `, enabling...`, "
            "`so teams can...`, `, which allows...`) into a separate paced consequence sentence introduced "
            "by `Consequently,`, `Thus,`, or `Therefore,`, or land the sentence cleanly on a concrete noun phrase."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
            "Hyland, K. (2005). Metadiscourse: Exploring Interaction in Writing. Continuum.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=(
            "Create+ drafts media pitches inside one shared workspace so communications teams can publish faster.",
            "Regular check-ins build trust across time zones while allowing engineers to surface blockers before deadlines slip.",
        ),
        examples_good=(
            "Create+ drafts media pitches in one shared workspace. Consequently, communications teams meet tighter publication schedules.",
            "Regular check-ins build trust across time zones. As a result, engineers report technical blockers ahead of project deadlines.",
        ),
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS3-G7-G8 & SHS RWS: Paced Consequence & Concrete Nominal End-Weight",
        deped_goal="Present consequences in paced standalone sentences or concrete noun phrases rather than trailing participial/payoff tails.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            occupied: list[tuple[int, int]] = []
            checks: list[tuple[re.Pattern[str], str, str]] = [
                (
                    _TRAILING_PARTICIPIAL_BENEFIT_RE,
                    "Compressed LLM trailing participial payoff clause detected.",
                    "Split into a paced consequence sentence ('Consequently, ...' / 'As a result, ...') or land on a concrete noun phrase.",
                ),
                (
                    _TRAILING_SO_BENEFIT_RE,
                    "Compressed LLM trailing 'so [X] can [verb]' benefit clause detected.",
                    "Split into a paced consequence sentence ('Consequently, ...' / 'Therefore, ...') or condense to a concrete noun phrase ('for faster publication').",
                ),
                (
                    _DRAMATIC_VERB_ENDING_RE,
                    "Corporate-blog verb-ending cadence ('before deadlines slip') detected.",
                    "Land the sentence on a concrete noun phrase ('ahead of project deadlines').",
                ),
            ]
            if sent.word_count >= 24:
                checks.append(
                    (
                        _TRAILING_WHICH_CONSEQUENCE_RE,
                        "Long sentence packs a trailing ', which <consequence verb>' clause onto the end.",
                        "Split into two paced sentences using an explicit consequence transition ('Consequently,', 'Thus,', 'Therefore,').",
                    )
                )
            for pattern, msg, sugg in checks:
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


def _is_dense_compound_modifier(word_lower: str) -> bool:
    if word_lower in _LEXICALIZED_HYPHEN_EXACT:
        return False
    if word_lower.startswith(_LEXICALIZED_HYPHEN_PREFIXES):
        return False
    return word_lower.endswith(_COMPRESSED_MODIFIER_SUFFIXES) or word_lower.count("-") >= 2


class DISC009UnpackedClarityRule(Rule):
    metadata = RuleMetadata(
        code="DISC009",
        family=RuleFamily.DISC,
        title="Nominal Pre-Modification Compression, Parenthetical Cargo-Dump, or Overloaded Enumeration",
        default_severity=Severity.WARNING,
        summary=(
            "Flags compressed AI-academic packing that conflicts with DepEd Philippine English sentence unity: "
            "heavy parenthetical list dumps, stacked hyphenated compound pre-modifiers, and independent clauses "
            "forced onto the end of an enumeration sentence."
        ),
        rationale=(
            "Biber & Gray (2010) and Markey et al. (2024) show that instruction-tuned LLMs exaggerate "
            "Inner-Circle nominal compression by stacking hyphenated pre-modifiers and stuffing lists inside "
            "parentheses. By contrast, Philippine English instruction under the DepEd K to 12 and MATATAG "
            "curricula (Grades 4-10) and SHS Reading and Writing Skills emphasizes one clear job per sentence, "
            "explicit lexical reiteration ('The six profiles are...'), and head-noun-first post-modification "
            "(Halliday & Hasan, 1976; Martin, 2014)."
        ),
        linguistic_basis=(
            "DepEd Philippine English sentence unity and cohesion pedagogy contrasted with Biber/Markey "
            "nominal compression profiles."
        ),
        agent_directive=(
            "Please keep one clear job per sentence: unpack stacked hyphenated modifiers into post-modifying "
            "clauses, move long parenthetical lists into a follow-up sentence using explicit noun repetition, "
            "and end enumeration sentences cleanly before starting a new point."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 4-10) and SHS Reading and Writing Skills.",
            "Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",
            "Biber, D., & Gray, B. (2010). Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. Journal of English for Academic Purposes, 9(1), 2-20.",
            "Martin, I. P. (2014). Philippine English revisited. World Englishes, 33(1), 50-59.",
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
        ),
        examples_bad=(
            "To govern register variation, the compiler defines six profiles (general, formal, technical, terse, academic, and academic-intl).",
            "This study introduces a zero-dependency corpus-calibrated diagnostic-aware prose compiler for university papers.",
            "The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD, and every rule in the registry must declare a published source.",
        ),
        examples_good=(
            "To govern register variation, the compiler defines six profiles. The six profiles are general, formal, technical, terse, academic, and academic-intl.",
            "This study introduces a deterministic prose compiler that runs with zero external dependencies and scores style against a calibrated corpus.",
            "The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD. Every rule in the registry must declare a published source.",
        ),
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="KS2-G4 & SHS RWS: Sentence Unity (S-TV-DO/S-LV-C), Unpacked Clarity & Lexical Reiteration",
        deped_goal="Keep one communicative job per sentence, unpack dense pre-modifiers post-nominally, and carry nouns forward via lexical reiteration.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            sent_raw = doc.raw_text[sent.start : sent.end]
            sent_masked = doc.masked_text[sent.start : sent.end]

            # 1. Heavy non-citation parenthetical cargo-dump (4+ comma-separated prose items,
            #    5+ non-e.g. code-list items, or >= 12 prose words inside masked text).
            for pm in _PARENTHETICAL_SPAN_RE.finditer(sent_masked):
                inner_masked = pm.group(1).strip()
                inner_raw = sent_raw[pm.start(1) : pm.end(1)].strip()
                if _CITATION_LIKE_RE.search(inner_raw):
                    continue
                if inner_masked.lower().startswith(("e.g.", "i.e.")):
                    continue
                word_count = len(re.findall(r"[A-Za-z0-9]+", inner_masked))
                prose_items = [part.strip() for part in inner_masked.split(",") if part.strip()]
                comma_count = inner_masked.count(",")
                if len(prose_items) >= 4 or comma_count >= 4 or word_count >= 12:
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=sent.start + pm.start(),
                            end=sent.start + pm.end(),
                            message=(
                                "Heavy parenthetical cargo-dump packs secondary enumeration or elaboration "
                                "inside another sentence."
                            ),
                            matched_text=sent_raw[pm.start() : pm.end()],
                            suggestions=(
                                "Unpack this parenthetical into its own follow-up sentence using explicit lexical reiteration (e.g., 'The six profiles are...').",
                            ),
                        )
                    )
                    break

            # 2. Stacked hyphenated pre-modifier compression (3+ dense compounds in one sentence,
            #    or 2 adjacent dense compound modifiers stacked back-to-back).
            compound_matches = [
                hm
                for hm in _HYPHEN_COMPOUND_RE.finditer(sent_masked)
                if _is_dense_compound_modifier(hm.group(0).lower())
            ]
            adjacent_pair: tuple[re.Match[str], re.Match[str]] | None = None
            for i in range(len(compound_matches) - 1):
                between = sent_masked[compound_matches[i].end() : compound_matches[i + 1].start()]
                if between.strip() == "":
                    adjacent_pair = (compound_matches[i], compound_matches[i + 1])
                    break
            if adjacent_pair is not None:
                s = sent.start + adjacent_pair[0].start()
                e = sent.start + adjacent_pair[1].end()
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=s,
                        end=e,
                        message=(
                            "Adjacent stacked hyphenated pre-modifiers compress multiple concepts before one noun."
                        ),
                        matched_text=doc.raw_text[s:e],
                        suggestions=(
                            "Unpack stacked pre-modifiers into head-noun-first post-modification ('a tool that...', 'standards of...').",
                        ),
                    )
                )
            elif len(compound_matches) >= 3:
                s = sent.start + compound_matches[0].start()
                e = sent.start + compound_matches[-1].end()
                samples = ", ".join(m.group(0) for m in compound_matches[:3])
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=s,
                        end=e,
                        message=(
                            f"Dense compound-modifier stacking ({len(compound_matches)} hyphenated modifiers "
                            f"in one sentence: {samples})."
                        ),
                        matched_text=doc.raw_text[s:e],
                        suggestions=(
                            "Unpack dense pre-modifiers into clearer clauses or 'of'-phrases so each sentence breathes.",
                        ),
                    )
                )

            # 3. Overloaded enumeration tail (", and <item>, and <new independent clause>").
            em = _OVERLOADED_ENUM_TAIL_RE.search(sent_raw)
            if em is not None:
                tail_start = sent.start + em.start(1)
                tail_end = sent.start + em.end(1)
                has_tail_verb = any(
                    vc.start >= tail_start and vc.end <= tail_end for vc in sent.verb_chains
                )
                if has_tail_verb:
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=tail_start,
                            end=tail_end,
                            message=(
                                "Separate independent clause forced onto the end of an enumeration sentence."
                            ),
                            matched_text=doc.raw_text[tail_start:tail_end].strip(),
                            suggestions=(
                                "End the enumeration sentence cleanly after the last item, then start a new sentence (or open with 'Additionally,' / 'Furthermore,').",
                            ),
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
    DISC009UnpackedClarityRule(),
)
