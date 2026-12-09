"""DepEd K-12, MATATAG, and Senior High School curriculum rules (ORG001, COH001, LANG001, MECH001-MECH005)."""

from __future__ import annotations

import re

from pheng_compiler.discourse_ast import _content_lemmas, analyze_discourse
from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_DEPED_CURRICULUM_CITATIONS: tuple[str, ...] = (
    "Department of Education (DepEd) (2016). K to 12 Curriculum Guide: English (Grade 1 to Grade 10). DepEd.",
    "Department of Education (DepEd) (2023). MATATAG Curriculum: English Shaping Paper and Curriculum Guides (Grades 2-10). DepEd.",
    "Department of Education (DepEd) (2016/2020). Senior High School Core Subject: Reading and Writing Skills. DepEd.",
)

_COH001_UNATTENDED_RE = re.compile(
    r"^(This|These|That)\s+(proves?|shows?|suggests?|indicates?|means?|confirms?|"
    r"demonstrates?|reveals?|highlights?|implies?|explains?|illustrates?|"
    r"improves?|reduces?|increases?|ensures?|creates?|causes?|is|was|are|were|has|have)\b"
)
_ACAD002_OWNED_THIS_RE = re.compile(
    r"^(This|These)\s+(proves?|shows?|suggests?|indicates?|means?|confirms?|"
    r"demonstrates?|reveals?|highlights?|implies?|explains?|illustrates?|is|was|are|were)\b"
)

_LANG001_ABSOLUTE_MAP: dict[str, tuple[str, ...]] = {
    "undeniably proves": ("strongly suggests", "indicates"),
    "100% confirms": ("is consistent with", "supports"),
    "100% guarantees": ("strongly supports", "helps ensure"),
    "always works without fail": ("performs reliably under tested conditions",),
    "everyone knows that": ("evidence indicates that", "many practitioners note that"),
    "proves beyond any doubt": ("strongly indicates", "provides evidence that"),
    "the single best way ever": ("an effective method for",),
}
_LANG001_PATTERNS = compile_phrase_patterns(_LANG001_ABSOLUTE_MAP)

_ORG_TIE_PRONOUNS: tuple[str, ...] = ("this ", "these ", "that ", "those ", "such ", "it ", "they ", "he ", "she ")

_SVA_PLURAL_NOUN_EXCEPTIONS: frozenset[str] = frozenset(
    {
        "news", "physics", "mathematics", "statistics", "economics", "ethics", "linguistics",
        "series", "species", "means", "process", "status", "basis", "analysis", "thesis",
        "focus", "campus", "class", "congress", "business", "progress", "stress", "access",
        "success", "address", "less", "this", "thus", "plus", "glass", "mass", "pass",
        "loss", "cross", "press", "gas", "bias", "atlas", "canvas", "corpus",
    }
)
_SVA_QUANTIFIER_PLURAL_SINGULAR_RE = re.compile(
    r"\b(?:these|those|many|several|both)\s+([a-z]{3,}s)\s+"
    r"(is|was|has|does|shows|indicates|suggests|demonstrates|proves|reveals|improves|requires|contains|needs|causes|creates)\b",
    re.IGNORECASE,
)
_SVA_THE_COUNT_PLURAL_SINGULAR_RE = re.compile(
    r"\bthe\s+(students|respondents|participants|teachers|researchers|schools|results|findings|"
    r"scores|factors|metrics|records|reports|drafts|rules|models|systems|teams|users|"
    r"errors|issues|items|steps|papers|studies|methods|tools|writers|readers)\s+(is|was|has|does)\b",
    re.IGNORECASE,
)
_SVA_SINGULAR_PLURAL_VERB_RE = re.compile(
    r"\b(?:each\s+of\s+the\s+[a-z]{3,}s|(?:this|that|every|each)\s+"
    r"(?:student|respondent|participant|teacher|researcher|study|paper|report|system|"
    r"model|method|finding|result|school|office|unit|team|rule|learner|writer|reader))\s+"
    r"(are|were|have|do)\b",
    re.IGNORECASE,
)
_SVA_PRONOUN_CONCORD_RE = re.compile(
    r"\b(?:(he|she|it)\s+(are|were|have)|(they|we)\s+(is|was|has))\b",
    re.IGNORECASE,
)

_DANGLING_PARTICIPLE_RE = re.compile(
    r"^(Walking|Running|Reading|Writing|Reviewing|Checking|Entering|Driving|Looking|"
    r"Sitting|Standing|Working|Studying|Holding|Opening|Closing)\b[^.!?\n,]{2,45},\s+"
    r"(?:the\s+(?:report|paper|study|system|data|results|findings|microscope|survey|rubric|"
    r"budget|table|form|document|model|algorithm|file|log|server|schedule)|it)\s+"
    r"(?:showed|indicated|revealed|concluded|ran|failed|fell|moved|appeared|remained|was|were|is|are|had|has)\b",
)

_PARALLEL_VBG_TO_RE = re.compile(
    r"\b([a-z]{3,}ing)\b([^.!?\n,;]{0,25}),\s+([a-z]{3,}ing)\b([^.!?\n,;]{0,25}),\s+and\s+(to\s+[a-z]{2,})\b",
    re.IGNORECASE,
)
_PARALLEL_TO_VBG_RE = re.compile(
    r"\b(to\s+[a-z]{2,})\b([^.!?\n,;]{1,30}),\s+(to\s+[a-z]{2,})\b([^.!?\n,;]{1,30}),\s+and\s+([a-z]{3,}ing)\b",
    re.IGNORECASE,
)
_NON_INFINITIVE_TO_PREV: frozenset[str] = frozenset({"used", "due", "according", "prior", "up", "close", "next"})


class ORG001ParagraphUnityRule(Rule):
    metadata = RuleMetadata(
        code="ORG001",
        family=RuleFamily.DISC,
        title="Paragraph Unity and Controlling-Idea Drift",
        default_severity=Severity.WARNING,
        summary=(
            "Flags substantive paragraphs whose closing sentence breaks topic unity by introducing an "
            "unrelated idea without lexical carryover or a logical transition."
        ),
        rationale=(
            "DepEd Key Stage 2 and Senior High School Reading and Writing Skills enforce the 'One Idea' "
            "rule of paragraph unity: every supporting and closing sentence must develop the topic sentence's "
            "controlling idea through lexical carryover or explicit transitions."
        ),
        linguistic_basis="DepEd Paragraph Unity & SHS Organization property (Halliday & Hasan, 1976).",
        agent_directive=(
            "Please keep one controlling idea per paragraph: move the unrelated closing point into its own "
            "paragraph or connect it explicitly to the topic noun with a transition."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="KS1-2 (G3-G5) & SHS RWS: Paragraph Unity & Organization",
        deped_goal="Dedicate each paragraph to one clear controlling idea from topic sentence to closing sentence.",
        citations=_DEPED_CURRICULUM_CITATIONS
        + ("Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",),
        examples_bad=(
            "Reading comprehension depends on explicit vocabulary instruction across Grade 4 classrooms. "
            "Teachers introduce new words before each story. Guided reading sessions help learners connect "
            "context clues to main ideas. Meanwhile, cafeteria menus require weekly inspection.",
        ),
        examples_good=(
            "Reading comprehension depends on explicit vocabulary instruction across Grade 4 classrooms. "
            "Teachers introduce new words before each story. Guided reading sessions help learners connect "
            "context clues to main ideas. Consequently, consistent vocabulary support strengthens reading fluency.",
        ),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for block in doc.blocks:
            if block.kind != "paragraph" or len(block.sentences) < 4:
                continue
            if sum(s.word_count for s in block.sentences) < 60:
                continue
            topic = block.sentences[0]
            prev = block.sentences[-2]
            last = block.sentences[-1]
            if last.opening_transition_role != "bare":
                continue
            last_low = last.text.lstrip().lower()
            if last_low.startswith(_ORG_TIE_PRONOUNS):
                continue
            topic_lemmas = _content_lemmas(topic)
            prev_lemmas = _content_lemmas(prev)
            last_lemmas = _content_lemmas(last)
            if not last_lemmas or not topic_lemmas:
                continue
            if not (last_lemmas & topic_lemmas) and not (last_lemmas & prev_lemmas):
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=last.start,
                        end=last.end,
                        message=(
                            "Closing sentence breaks paragraph unity (no shared topic nouns or "
                            "transitional link back to the paragraph's controlling idea)."
                        ),
                        matched_text=last.text,
                        suggestions=(
                            "Move this unrelated point into a separate paragraph or anchor it back to the topic noun.",
                        ),
                    )
                )
        return diagnostics


class COH001DemonstrativeReferenceRule(Rule):
    metadata = RuleMetadata(
        code="COH001",
        family=RuleFamily.DISC,
        title="Unattended Demonstrative Reference ('This/That + verb')",
        default_severity=Severity.WARNING,
        summary=(
            "Flags ambiguous sentence-initial bare demonstratives ('This shows...', 'That means...') "
            "without a reiterated shell noun across prose registers."
        ),
        rationale=(
            "DepEd Grade 8 Quarter 3 (Cohesive Devices) and Halliday & Hasan (1976) emphasize clear "
            "reference and lexical reiteration so readers never have to guess what 'This' or 'That' stands for."
        ),
        linguistic_basis="Halliday & Hasan (1976) demonstrative reference and shell-noun reiteration.",
        agent_directive=(
            "Kindly pair sentence-initial `This`, `These`, or `That` with an explicit head noun "
            "(e.g., `This finding shows...`, `This step improves...`)."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS3-G8-Q3 & SHS RWS: Cohesive Devices & Pronoun/Reference Clarity",
        deped_goal="Keep every demonstrative reference anchored by pairing 'This/These/That' with a reiterated head noun.",
        citations=_DEPED_CURRICULUM_CITATIONS
        + ("Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",),
        examples_bad=("This improves clarity across regional offices.",),
        examples_good=("This revision improves clarity across regional offices.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        in_academic = profile.name.value in {"academic", "academic-intl"}
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            m = _COH001_UNATTENDED_RE.match(sent_masked)
            if not m:
                continue
            # Preserve ACAD002 ownership of academic unattended This/These so spans are never double-penalized.
            if in_academic and _ACAD002_OWNED_THIS_RE.match(sent_masked):
                continue
            abs_s = sent.start + m.start()
            abs_e = sent.start + m.end()
            matched = doc.raw_text[abs_s:abs_e]
            det = m.group(1)
            verb = m.group(2)
            noun_hint = "findings" if det == "These" else "finding"
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=abs_s,
                    end=abs_e,
                    message=f"Unattended demonstrative '{matched}' lacks an explicit head noun.",
                    matched_text=matched,
                    suggestions=(f"{det} {noun_hint} {verb}", f"{det} pattern {verb}"),
                )
            )
        return diagnostics


class LANG001EpistemicAssertionRule(Rule):
    metadata = RuleMetadata(
        code="LANG001",
        family=RuleFamily.PRAG,
        title="Uncalibrated Dogmatic Assertion (Fact vs. Opinion)",
        default_severity=Severity.WARNING,
        summary=(
            "Flags sweeping, unhedged certainty absolutes ('undeniably proves', '100% guarantees', "
            "'everyone knows that') in general, formal, and technical prose."
        ),
        rationale=(
            "DepEd Grade 8 Q2 (Opinion-Marking Signals) and Grade 10 Q2 (Opinions vs. Assertions) "
            "teach Filipino writers to distinguish verifiable facts from confident assertions and subjective claims."
        ),
        linguistic_basis="DepEd epistemic fact-opinion-assertion calibration.",
        agent_directive=(
            "Please replace the sweeping absolute with grounded evidence or calibrated framing "
            "(e.g., `evidence indicates`, `supports`, `under tested conditions`)."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS3-G8-Q2 & G10-Q2: Opinion-Marking Signals, Opinions & Assertions",
        deped_goal="Separate verified facts, empirical inferences, and viewpoints transparently with accountable framing.",
        citations=_DEPED_CURRICULUM_CITATIONS,
        examples_bad=("Everyone knows that this method 100% guarantees higher scores.",),
        examples_good=("Classroom data indicate that this method supports higher writing scores.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_LANG001_PATTERNS,
            message_template="Uncalibrated absolute assertion '{matched}' blurs fact and opinion.",
        )


class MECH001SentenceBoundaryRule(Rule):
    metadata = RuleMetadata(
        code="MECH001",
        family=RuleFamily.LEX,
        title="Comma Splice or Standalone Subordinator Fragment",
        default_severity=Severity.ERROR,
        summary=(
            "Flags clear comma splices joining two independent clauses with only a comma, as well as "
            "standalone subordinate-clause fragments lacking a main clause."
        ),
        rationale=(
            "DepEd Key Stages 1-3 (Grades 2-8) prioritize distinguishing complete sentences from "
            "fragments and run-on comma splices so clause boundaries stay unambiguous."
        ),
        linguistic_basis="DepEd sentence completeness and clause-boundary mechanics.",
        agent_directive=(
            "Please fix the sentence boundary: replace the comma splice with a period or semicolon "
            "(or a coordinating conjunction), or attach the subordinate fragment to a complete main clause."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS1-3 (G2-G7): Sentence Completeness, Fragments & Comma Splices",
        deped_goal="Mark every independent thought with complete sentence boundaries and avoid comma splices or stray fragments.",
        citations=_DEPED_CURRICULUM_CITATIONS,
        examples_bad=("The survey ended on Friday, they compiled the responses immediately.", "Because the server restarted."),
        examples_good=("The survey ended on Friday, and they compiled the responses immediately.", "Because the server restarted, the job resumed."),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            if sent.has_comma_splice:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message="Comma splice joins two independent clauses without a coordinator or semicolon.",
                        matched_text=sent.text,
                        suggestions=("Split into two sentences or join with '; ' or ', and '.",),
                    )
                )
            elif (
                sent.sentence_class == "fragment"
                and len(sent.clauses) == 1
                and sent.clauses[0].subordinator in {"because", "although", "even though", "whereas", "unless", "provided that", "given that"}
                and len(sent.verb_chains) >= 1
                and sent.word_count >= 4
                and not sent.is_question
            ):
                comma_idx = sent.text.find(",")
                has_main_after_comma = False
                if comma_idx != -1:
                    after_comma = sent.text[comma_idx + 1 :].lstrip().lower()
                    if not after_comma.startswith(("and ", "or ", "but ")):
                        has_main_after_comma = any(
                            vc.start > sent.start + comma_idx for vc in sent.verb_chains
                        )
                if has_main_after_comma:
                    continue
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message=(
                            f"Standalone subordinate fragment ('{sent.clauses[0].subordinator}...') "
                            "lacks an independent main clause."
                        ),
                        matched_text=sent.text,
                        suggestions=("Attach this subordinate clause to a main clause or remove the subordinator.",),
                    )
                )
        return diagnostics


class MECH002SubjectVerbAgreementRule(Rule):
    metadata = RuleMetadata(
        code="MECH002",
        family=RuleFamily.LEX,
        title="Core Subject-Verb Agreement Error",
        default_severity=Severity.ERROR,
        summary="Flags indisputable subject-verb number mismatches across standard English subjects and verbs.",
        rationale=(
            "DepEd Key Stage 1 and 2 grammar standards establish basic subject-verb concord early as the "
            "backbone of grammatical mechanics."
        ),
        linguistic_basis="DepEd Grade 2-6 subject-verb agreement and ICE-PHI acrolectal concord.",
        agent_directive="Please match the finite verb number to its grammatical subject.",
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS1-2 (G2-G6): Subject-Verb Agreement",
        deped_goal="Keep subjects and finite verbs aligned in grammatical number across all clauses.",
        citations=_DEPED_CURRICULUM_CITATIONS
        + ("Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",),
        examples_bad=("The results was consistent, and each student have a copy.",),
        examples_good=("The results were consistent, and each student has a copy.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        occupied: list[tuple[int, int]] = []

        def add_hit(s: int, e: int, msg: str, sugg: str) -> None:
            if any(not (e <= os or s >= oe) for os, oe in occupied):
                return
            occupied.append((s, e))
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=s,
                    end=e,
                    message=msg,
                    matched_text=doc.raw_text[s:e],
                    suggestions=(sugg,),
                )
            )

        for m in _SVA_QUANTIFIER_PLURAL_SINGULAR_RE.finditer(doc.masked_text):
            noun = m.group(1).lower()
            if noun in _SVA_PLURAL_NOUN_EXCEPTIONS:
                continue
            add_hit(
                m.start(),
                m.end(),
                f"Plural subject '{noun}' requires a plural verb instead of '{m.group(2)}'.",
                "Use the plural verb ('are', 'were', 'have', 'do').",
            )

        for pattern, msg, sugg in (
            (
                _SVA_THE_COUNT_PLURAL_SINGULAR_RE,
                "Plural noun subject paired with singular verb.",
                "Use the plural verb ('are', 'were', 'have', 'do').",
            ),
            (
                _SVA_SINGULAR_PLURAL_VERB_RE,
                "Singular subject paired with plural verb.",
                "Use the singular verb ('is', 'was', 'has', 'does').",
            ),
            (
                _SVA_PRONOUN_CONCORD_RE,
                "Pronoun subject-verb agreement mismatch.",
                "Align the auxiliary verb with the pronoun subject.",
            ),
        ):
            for m in pattern.finditer(doc.masked_text):
                add_hit(m.start(), m.end(), msg, sugg)

        return diagnostics


class MECH003ModifierAndSVClarityRule(Rule):
    metadata = RuleMetadata(
        code="MECH003",
        family=RuleFamily.DISC,
        title="Dangling Participial Opener or Buried Main Verb",
        default_severity=Severity.WARNING,
        summary=(
            "Flags dangling participial modifiers opening a sentence with an inanimate subject, and "
            "extreme subject-verb separation (>= 18 tokens) that obscures S-TV-DO / S-LV-C clarity."
        ),
        rationale=(
            "DepEd Grades 4-6 basic sentence patterns (`S-TV-DO`, `S-LV-C`) and Grades 8-9 verbal "
            "competencies require keeping the main verb close to its subject and ensuring participial "
            "openers modify an explicit agent."
        ),
        linguistic_basis="DepEd Grade 4 sentence patterns and Grade 8-9 participial modifier placement.",
        agent_directive=(
            "Please keep the subject and main verb close together by moving long modifiers after the "
            "main verb or into a follow-up sentence, and ensure participial openers match a human agent."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS2-G4 (S-TV-DO/S-LV-C) & KS3-G8-G9: Verbals & Modifier Placement",
        deped_goal="Anchor every sentence with an early subject-verb core and properly attached participial modifiers.",
        citations=_DEPED_CURRICULUM_CITATIONS,
        examples_bad=("Walking into the laboratory, the report concluded that scores improved.",),
        examples_good=("After reviewing the laboratory records, the researchers concluded that scores improved.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind != "paragraph":
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            m_dang = _DANGLING_PARTICIPLE_RE.match(sent_masked)
            if m_dang:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start + m_dang.start(),
                        end=sent.start + m_dang.end(),
                        message="Dangling participial opener attaches an action verbal to an inanimate subject.",
                        matched_text=doc.raw_text[sent.start + m_dang.start() : sent.start + m_dang.end()],
                        suggestions=("Supply the human agent after the comma or rewrite as a full subordinate clause.",),
                    )
                )
            elif sent.subject_verb_distance >= 18 and len(sent.verb_chains) >= 1:
                first_vc_start = sent.verb_chains[0].start
                pre_verb_toks = [t for t in sent.tokens if sent.start <= t.start < first_vc_start and t.text[0].isalpha()]
                extra_proper = sum(1 for t in pre_verb_toks[1:] if t.text[0].isupper())
                effective_dist = sent.subject_verb_distance - extra_proper
                if effective_dist >= 20:
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=sent.start,
                            end=sent.end,
                            message=(
                                f"Subject and main verb are separated by {sent.subject_verb_distance} words, "
                                "obscuring DepEd S-TV-DO / S-LV-C clarity."
                            ),
                            matched_text=sent.text,
                            suggestions=("Move long modifiers after the main verb or split into two shorter sentences.",),
                        )
                    )
        return diagnostics


class MECH004ParallelismRule(Rule):
    metadata = RuleMetadata(
        code="MECH004",
        family=RuleFamily.DISC,
        title="Faulty Grammatical Parallelism in Coordinated Series",
        default_severity=Severity.WARNING,
        summary="Flags mixed-form coordinated verbal series ('reading, writing, and to edit' or 'to design, to build, and verifying').",
        rationale=(
            "DepEd Grades 9-10 and SHS Reading and Writing Skills explicitly teach grammatical parallelism "
            "so coordinated series maintain symmetrical structure and effortless readability."
        ),
        linguistic_basis="DepEd Grades 9-10 parallelism and SHS cohesion norms.",
        agent_directive=(
            "Please align all coordinated items in the series into the same grammatical form "
            "(all gerunds `-ing` or all `to`-infinitives)."
        ),
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS3-G9-G10: Parallelism in Words, Phrases & Clauses",
        deped_goal="Keep coordinated items grammatically parallel across lists and comparisons.",
        citations=_DEPED_CURRICULUM_CITATIONS,
        examples_bad=("The workshop covers reading carefully, taking notes, and to summarize findings.",),
        examples_good=("The workshop covers reading carefully, taking notes, and summarizing findings.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind not in {"paragraph", "list_item"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            for pattern in (_PARALLEL_VBG_TO_RE, _PARALLEL_TO_VBG_RE):
                for m in pattern.finditer(sent_masked):
                    prefix_words = sent_masked[: m.start()].lower().split()
                    if pattern is _PARALLEL_TO_VBG_RE and prefix_words and prefix_words[-1] in _NON_INFINITIVE_TO_PREV:
                        continue
                    s = sent.start + m.start()
                    e = sent.start + m.end()
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=s,
                            end=e,
                            message="Faulty parallelism mixes gerund ('-ing') and infinitive ('to + verb') forms in one series.",
                            matched_text=doc.raw_text[s:e],
                            suggestions=("Align all items in the series to the same form (either all '-ing' or all 'to + verb').",),
                        )
                    )
        return diagnostics


class MECH005AcronymIntroductionRule(Rule):
    metadata = RuleMetadata(
        code="MECH005",
        family=RuleFamily.LEX,
        title="Unintroduced Non-Standard Acronym on First Mention",
        default_severity=Severity.INFO,
        summary=(
            "Advises spelling out specialized acronyms on first mention (`Full Term (ACR)`) in formal "
            "and academic prose while preserving universal and Philippine institutional acronyms."
        ),
        rationale=(
            "DepEd Senior High School Reading and Writing Skills (Mechanics) explicitly requires writers "
            "to introduce specialized abbreviations and acronyms on first use so readers never guess."
        ),
        linguistic_basis="DepEd SHS Mechanics: Abbreviations and Acronyms.",
        agent_directive="On first mention in body prose, please spell out the specialized acronym in `Full Name (ACR)` format.",
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="SHS RWS Q1: Mechanics (Abbreviations & Acronyms)",
        deped_goal="Introduce non-universal acronyms with their full expansion on first mention.",
        citations=_DEPED_CURRICULUM_CITATIONS,
        examples_bad=("The ZQXM protocol governs regional submissions.",),
        examples_good=("The Zero-Queue Exchange Mechanism (ZQXM) protocol governs regional submissions.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        discourse = doc.discourse if doc.discourse is not None else analyze_discourse(doc)
        diagnostics: list[Diagnostic] = []
        for s, e, acr in discourse.unintroduced_acronyms:
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=s,
                    end=e,
                    message=f"Acronym '{acr}' appears without an explicit first-mention expansion.",
                    matched_text=doc.raw_text[s:e],
                    suggestions=(f"Introduce as 'Full Term ({acr})' on first mention.",),
                )
            )
        return diagnostics


RULES: tuple[Rule, ...] = (
    ORG001ParagraphUnityRule(),
    COH001DemonstrativeReferenceRule(),
    LANG001EpistemicAssertionRule(),
    MECH001SentenceBoundaryRule(),
    MECH002SubjectVerbAgreementRule(),
    MECH003ModifierAndSVClarityRule(),
    MECH004ParallelismRule(),
    MECH005AcronymIntroductionRule(),
)
