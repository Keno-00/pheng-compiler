"""Philippine academic & thesis prose rules (ACAD001-ACAD005), strictly research-backed."""

from __future__ import annotations

import re

from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns
from pheng_compiler.syntax import ALL_AUX, COMMON_BASE_VERBS

_OVER_BOOSTER_MAP: dict[str, tuple[str, ...]] = {
    "proves beyond doubt": ("strongly suggests", "indicates", "provides evidence that"),
    "proves beyond a shadow of a doubt": ("strongly suggests", "indicates"),
    "undeniably proves": ("strongly indicates", "suggests", "supports the view that"),
    "definitely proves": ("indicates", "suggests", "supports"),
    "conclusively proves": ("indicates", "provides compelling evidence that"),
    "100% confirms": ("is consistent with", "strongly supports"),
    "without any doubt proves": ("strongly suggests", "appears to confirm"),
    "proves that": ("suggests that", "indicates that", "provides evidence that"),
    "undeniably": ("notably", "strongly"),
    "indisputably": ("notably", "widely"),
    "irrefutably": ("strongly", "substantially"),
    "unquestionably": ("notably", "largely"),
    "without exception": ("in nearly all cases", "consistently"),
    "always guarantees": ("tends to support", "generally promotes"),
    "completely eliminates": ("substantially reduces", "largely mitigates"),
    "improves all": ("improves many", "appears to improve"),
    "applies to all": ("applies broadly to", "is observed across"),
    "works for every": ("performs effectively across", "supports most"),
}
_OVER_BOOSTER_PATTERNS = compile_phrase_patterns(_OVER_BOOSTER_MAP)

_INFORMAL_ACADEMIC_MAP: dict[str, tuple[str, ...]] = {
    "a lot of": ("numerous", "many", "substantial", "a considerable number of"),
    "lots of": ("numerous", "many", "considerable"),
    "kind of": ("somewhat", "partially", "a type of"),
    "sort of": ("somewhat", "partially"),
    "pretty much": ("largely", "essentially", "substantially"),
    "basically": ("fundamentally", "primarily", "in essence"),
    "stuff": ("material", "items", "factors", "data"),
    "things like that": ("similar factors", "related phenomena"),
    "huge": ("substantial", "marked", "considerable"),
    "hype": ("unverified claims", "speculative expectations"),
    "cheat very effectively": ("gain substantial speedups", "exploit precomputed shortcuts"),
    "effectively cheat": ("gain substantial speedups", "exploit precomputed shortcuts"),
    "and so on": ("and related factors", "among other elements"),
    "and so forth": ("and related factors", "among other elements"),
    "and the like": ("and related items", "and similar cases"),
}
_INFORMAL_ACADEMIC_PATTERNS = compile_phrase_patterns(_INFORMAL_ACADEMIC_MAP)

# Additional Chang & Swales (1999) / Hyland & Jiang (2017) / Gustilo et al. (2018/2019) academic informality features.
_SENT_INITIAL_COORD_RE = re.compile(r"^(And|But|Or)\b(?:\s*,|\s+[A-Za-z])")
_SECOND_PERSON_RE = re.compile(r"(?<![A-Za-z0-9_])(you|your|yourself|yourselves)(?![A-Za-z0-9_])", re.IGNORECASE)
_ETC_RE = re.compile(r"(?<![A-Za-z0-9_])(etc\.?)(?![A-Za-z0-9_])", re.IGNORECASE)
_UNATTENDED_THIS_RE = re.compile(
    r"^(This|These)\s+(proves?|shows?|suggests?|indicates?|means?|confirms?|"
    r"demonstrates?|reveals?|highlights?|implies?|explains?|illustrates?|is|was|are|were)\b"
)

_LOCAL_THESIS_LEXICOGRAMMAR_MAP: dict[str, tuple[str, ...]] = {
    "wherein": ("in which", "where"),
    "the researcher": ("this study", "the author", "we"),
    "the researchers": ("this study", "the authors", "we"),
}
_LOCAL_THESIS_PATTERNS = compile_phrase_patterns(_LOCAL_THESIS_LEXICOGRAMMAR_MAP)

_ZERO_ARTICLE_MAJORITY_RE = re.compile(
    r"(?<!\bthe\s)(?<!\ba\s)\b(majority\s+of)\b",
    re.IGNORECASE,
)

_INTL_FALSE_FRIENDS_MAP: dict[str, tuple[str, ...]] = {
    "masteral": ("master's",),
    "celebrant": ("celebrator",),
    "celebrants": ("celebrators",),
    "batchmate": ("cohort member", "classmate"),
    "batchmates": ("cohort members", "classmates"),
    "comfort room": ("restroom",),
    "based from": ("based on",),
    "in behalf of": ("on behalf of",),
    "researches": ("research", "studies"),
    "trainings": ("training", "training sessions"),
}
_INTL_FALSE_FRIENDS_PATTERNS = compile_phrase_patterns(_INTL_FALSE_FRIENDS_MAP)

_INTL_CONTEXTUAL_FALSE_FRIENDS: tuple[tuple[re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        re.compile(
            r"\b(tak(?:e|es|ing)|took)\s+up\s+(?:a\s+|an\s+|their\s+|his\s+|her\s+)?"
            r"(?:degree|course|program|engineering|nursing|medicine|law|education|linguistics|"
            r"computer\s+science|master['’]s|doctoral|undergraduate)\b",
            re.IGNORECASE,
        ),
        "Localized Philippine phrasing 'take up [degree/course]' is typically revised for international journals.",
        ("pursue", "study", "enroll in"),
    ),
    (
        re.compile(
            r"\b(fill(?:s|ed|ing)?\s+up)\s+(?:the\s+|a\s+|an\s+|each\s+|their\s+)?"
            r"(?:form|forms|questionnaire|questionnaires|survey|surveys|sheet|sheets|instrument)\b",
            re.IGNORECASE,
        ),
        "Localized PhEng 'fill up [form]' is typically revised to 'fill out' or 'complete' internationally.",
        ("fill out", "complete"),
    ),
    (
        re.compile(r"\b(salvag(?:e|es|ed|ing))\b", re.IGNORECASE),
        "Lexical false friend 'salvage' means 'extrajudicial killing' in PhEng but 'rescue/recover' internationally.",
        ("Clarify with 'recover'/'reclaim' or 'extrajudicially kill' for international readers.",),
    ),
)

_MANDATIVE_TRIGGERS = (
    r"(?:recommends?|recommended|suggests?|suggested|proposes?|proposed|"
    r"requires?|required|insists?|insisted|urges?|urged|advises?|advised|"
    r"requests?|requested|demands?|demanded|"
    r"essential|imperative|important|necessary|vital|crucial|urgent|mandatory|advisable|"
    r"recommendation|requirement|proposal|suggestion|directive|request|demand)"
)

_MANDATIVE_SHOULD_RE = re.compile(
    rf"\b{_MANDATIVE_TRIGGERS}\s+that\s+"
    r"[^.!?\n]{1,60}?\bshould\s+([A-Za-z]+)\b",
    re.IGNORECASE,
)

_MANDATIVE_NEG_INDICATIVE_RE = re.compile(
    rf"\b{_MANDATIVE_TRIGGERS}\s+that\s+"
    r"[^.!?\n,;]{1,50}?\b((?:does|do)\s+not|doesn['’]t|don['’]t)\s+([A-Za-z]+)\b",
    re.IGNORECASE,
)

_MANDATIVE_CLAUSE_RE = re.compile(
    rf"\b{_MANDATIVE_TRIGGERS}\s+that\s+"
    r"([^.!?\n,;]{3,70})",
    re.IGNORECASE,
)
_WORD_SPAN_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")
_SINGULAR_MODIFIER_SKIP = frozenset({"not", "never", "always", "promptly", "immediately", "also"})
_INDICATIVE_BE_HAVE = {"is": "be", "was": "be", "has": "have", "does": "do"}
_EPISTEMIC_SUGGEST_SUBJECTS: frozenset[str] = frozenset(
    {
        "results", "result", "findings", "finding", "outcomes", "outcome", "data",
        "evidence", "scores", "score", "metrics", "metric", "analysis", "analyses",
        "study", "studies", "paper", "report", "table", "figure", "pattern", "patterns",
        "trend", "trends", "comparison", "comparisons", "evaluation", "evaluations",
        "benchmark", "benchmarks", "model", "models", "corpus", "corpora",
        "experiment", "experiments", "survey", "surveys", "observations",
        "measurements", "indicators", "numbers", "values", "statistics", "records",
    }
)
_PRE_TRIGGER_ADVERBS: frozenset[str] = frozenset(
    {
        "also", "further", "strongly", "clearly", "consistently", "largely",
        "broadly", "collectively", "already", "still", "therefore", "thus",
    }
)


def _indicative_stem(word_lower: str) -> str | None:
    if word_lower in _INDICATIVE_BE_HAVE:
        return _INDICATIVE_BE_HAVE[word_lower]
    if len(word_lower) <= 3 or not word_lower.endswith("s"):
        return None
    if word_lower.endswith(("ss", "us", "is", "ous", "ics")):
        return None
    if word_lower.endswith("ies") and len(word_lower) > 4:
        cand = word_lower[:-3] + "y"
        if cand in COMMON_BASE_VERBS:
            return cand
    if word_lower.endswith("es") and word_lower[:-2] in COMMON_BASE_VERBS:
        return word_lower[:-2]
    if word_lower[:-1] in COMMON_BASE_VERBS:
        return word_lower[:-1]
    return None


class ACAD001OverBoosterRule(Rule):
    metadata = RuleMetadata(
        code="ACAD001",
        family=RuleFamily.ACAD,
        title="Uncalibrated Academic Over-Boosting",
        default_severity=Severity.WARNING,
        summary="Flags dogmatic certainty boosters in thesis/research claims and guides toward calibrated hedging.",
        rationale=(
            "Studies of Philippine academic writing show that scholarly credibility relies on balancing "
            "commitment and caution through calibrated hedges ('suggests', 'indicates', 'appears to') "
            "rather than dogmatic over-boosting."
        ),
        linguistic_basis="Interactional metadiscourse (hedges vs. boosters) in Philippine academic papers.",
        agent_directive=(
            "Kindly replace the dogmatic certainty booster with calibrated academic hedging such as "
            "`suggests`, `indicates`, `appears to`, or `provides evidence that`."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Mojica, L. A. (2005). Filipino authors' ways of showing detachment/commitment in their English academic papers. Linguistic Society of the Philippines.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("The survey undeniably proves that the intervention 100% confirms our claim.",),
        examples_good=("The survey findings strongly suggest that the intervention supports our hypothesis.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS EAPP & Practical Research: Balanced Academic Stance & Hedging",
        deped_goal="Calibrate empirical claims with measured scholarly hedges rather than dogmatic boosters.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_OVER_BOOSTER_PATTERNS,
            message_template="Uncalibrated academic certainty booster '{matched}' detected.",
        )


class ACAD002InformalityLeakageRule(Rule):
    metadata = RuleMetadata(
        code="ACAD002",
        family=RuleFamily.ACAD,
        title="Informality Leakage in Academic/Thesis Prose",
        default_severity=Severity.WARNING,
        summary=(
            "Flags academic informality markers from Gustilo et al. (2018/2019) and Hyland & Jiang (2017): "
            "colloquial fillers, sentence-initial coordinators ('And'/'But'/'Or'), 2nd-person 'you', "
            "'etc.'/'and so on', unattended 'This + verb', direct body questions, and exclamation marks."
        ),
        rationale=(
            "Corpus investigations of Philippine undergraduate theses (Gustilo et al., 2018/2019) applying "
            "Chang & Swales (1999) and Hyland & Jiang (2017) identify colloquial quantifiers, sentence-initial "
            "conjunctions, second-person address, listing enders ('etc.'), unattended demonstratives, "
            "rhetorical questions, and exclamatory punctuation as register-breaking informality markers."
        ),
        linguistic_basis="Informality taxonomy in Philippine English theses vs. ICE-PHI learned writing.",
        agent_directive=(
            "Please replace the informal expression, sentence-initial coordinator, `etc.`, second-person "
            "pronoun, or exclamation mark with formal academic vocabulary and explicit noun-headed clauses."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing.",
            "Hyland, K., & Jiang, F. (2017). Is academic writing becoming more informal? English for Specific Purposes, 45, 40-51.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=("Basically, a lot of respondents had huge gains! And you can see why, etc.",),
        examples_good=("Primarily, numerous respondents exhibited substantial gains across the measured criteria.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS EAPP & RWS: Formal Academic Register & Objective Tone",
        deped_goal="Maintain formal academic register free of colloquial fillers, conversational pronouns, exclamation marks, or unattended demonstratives.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_INFORMAL_ACADEMIC_PATTERNS,
            message_template="Informal expression '{matched}' weakens academic/thesis register.",
        )
        for sent in doc.sentences:
            block_kind = doc.blocks[sent.block_index].kind
            if block_kind in {"heading", "table_row"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            if "!" in sent_masked:
                excl_idx = sent_masked.find("!")
                abs_pos = sent.start + excl_idx
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_pos,
                        end=abs_pos + 1,
                        message="Exclamation mark '!' is inappropriate in academic/thesis body prose.",
                        matched_text="!",
                        suggestions=("Replace '!' with a period '.' to maintain scholarly tone.",),
                    )
                )
            for m_etc in _ETC_RE.finditer(sent_masked):
                abs_s = sent.start + m_etc.start(1)
                abs_e = sent.start + m_etc.end(1)
                matched = doc.raw_text[abs_s:abs_e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_s,
                        end=abs_e,
                        message=f"Vague listing ender '{matched}' weakens academic precision.",
                        matched_text=matched,
                        suggestions=("Specify the exact items or use 'such as X and Y'.",),
                    )
                )
            if block_kind != "paragraph":
                continue
            m_coord = _SENT_INITIAL_COORD_RE.match(sent_masked)
            if m_coord:
                abs_s = sent.start + m_coord.start(1)
                abs_e = sent.start + m_coord.end(1)
                matched = doc.raw_text[abs_s:abs_e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_s,
                        end=abs_e,
                        message=f"Sentence-initial coordinating conjunction '{matched}' marks informal academic style.",
                        matched_text=matched,
                        suggestions=("In addition,", "However,", "Alternatively,"),
                    )
                )
            for m_2p in _SECOND_PERSON_RE.finditer(sent_masked):
                abs_s = sent.start + m_2p.start(1)
                abs_e = sent.start + m_2p.end(1)
                matched = doc.raw_text[abs_s:abs_e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_s,
                        end=abs_e,
                        message=f"Second-person pronoun '{matched}' introduces conversational address into academic prose.",
                        matched_text=matched,
                        suggestions=("Use third-person phrasing ('readers', 'practitioners', 'the analysis').",),
                    )
                )
            m_this = _UNATTENDED_THIS_RE.match(sent_masked)
            if m_this:
                abs_s = sent.start + m_this.start()
                abs_e = sent.start + m_this.end()
                matched = doc.raw_text[abs_s:abs_e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_s,
                        end=abs_e,
                        message=f"Unattended demonstrative '{matched}' lacks an explicit shell noun.",
                        matched_text=matched,
                        suggestions=(f"{m_this.group(1)} finding {m_this.group(2)}", f"{m_this.group(1)} pattern {m_this.group(2)}"),
                    )
                )
            if sent.is_question:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.end - 1,
                        end=sent.end,
                        message="Direct or rhetorical question in academic body paragraph lowers formal tone.",
                        matched_text=sent.text,
                        suggestions=("Convert the rhetorical question into a declarative research statement.",),
                    )
                )
        return diagnostics


class ACAD003LocalizedThesisLexicogrammarRule(Rule):
    metadata = RuleMetadata(
        code="ACAD003",
        family=RuleFamily.ACAD,
        title="Localized Philippine Thesis Lexicogrammar ('wherein', 'the researcher')",
        default_severity=Severity.WARNING,
        summary=(
            "Honored in local 'academic' theses; flagged in 'academic-intl' for international "
            "peer-reviewed copyediting."
        ),
        rationale=(
            "Corpus research documents localized connectors like 'wherein' and third-person "
            "'the researcher' self-reference in Philippine theses and ICE-PHI, which international "
            "journal copyeditors routinely revise to 'in which'/'where' and 'this study'/'we'."
        ),
        linguistic_basis="Philippine local thesis conventions vs. international journal copyediting norms.",
        agent_directive=(
            "For international peer-reviewed manuscripts, please revise local `wherein` to `in which` "
            "or `where`, and adjust `the researcher(s)` to `this study` or `we`."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Borlongan, A. M. (2017). Dissertation Acknowledgements in Philippine English. Komaba Journal of English Education.",
            "Borlongan, A. M., & Lim, J. H. (2020). Philippine English profile. Electronic World Atlas of Varieties of English (eWAVE 3.0).",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("Majority of respondents rated the framework wherein the researcher tested items.",),
        examples_good=("The majority of respondents rated the framework in which this study tested items.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS Practical Research vs. CHED Purposive Communication: Local Thesis vs. International Venue Lexicogrammar",
        deped_goal="Honor Philippine thesis style locally while adapting 'wherein', 'the researcher', and 'majority of' for international journals.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_LOCAL_THESIS_PATTERNS,
            message_template=(
                "Localized Philippine thesis phrasing '{matched}' is often revised for international journals."
            ),
        )
        for match in _ZERO_ARTICLE_MAJORITY_RE.finditer(doc.masked_text):
            s, e = match.start(1), match.end(1)
            matched = doc.raw_text[s:e]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=s,
                    end=e,
                    message=(
                        f"Zero-article '{matched}' is standard locally but usually revised to "
                        "'the majority of' in international journals."
                    ),
                    matched_text=matched,
                    suggestions=("the majority of", "most of"),
                )
            )
        return diagnostics


class ACAD004MandativeSubjunctiveRule(Rule):
    metadata = RuleMetadata(
        code="ACAD004",
        family=RuleFamily.ACAD,
        title="Non-Subjunctive Mandative Drift in Academic Recommendations",
        default_severity=Severity.WARNING,
        summary=(
            "Enforces the American-aligned bare mandative subjunctive over British 'should', "
            "indicative '-s'/'is', or 'does not' across verbal, adjectival, and nominal triggers."
        ),
        rationale=(
            "ICE-PHI corpus findings confirm that educated Philippine English aligns with American "
            "English bare mandative subjunctive ('recommended that the unit adopt...', 'it is essential "
            "that each office submit...') rather than British periphrastic 'should' or indicative inflections."
        ),
        linguistic_basis="ICE-PHI modal and mandative subjunctive distribution across verbal, adjectival, and nominal triggers.",
        agent_directive=(
            "Inside mandative `that`-clauses (after `recommend`, `essential`, `requirement`), please use "
            "the bare subjunctive (e.g., `recommended that the unit adopt...` or `essential that it be...`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Collins, P., Borlongan, A. M., & Yao, X. (2014). Modality in Philippine English: A diachronic study. Journal of English Linguistics, 42(1), 68-88.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("It is essential that the office should revise or submits the rubric.",),
        examples_good=("It is essential that the office revise and submit the rubric.",),
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS3-G8-G9 & SHS EAPP: Mood, Modality & Bare Mandative Subjunctive",
        deped_goal="Use the bare mandative subjunctive inside recommendation and requirement 'that'-clauses.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        matched_spans: list[tuple[int, int]] = []

        for match in _MANDATIVE_SHOULD_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start() : match.end()]
            verb = match.group(1)
            matched_spans.append((match.start(), match.end()))
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(),
                    end=match.end(),
                    message=(
                        f"British-style mandative 'should {verb}' in academic recommendation clause."
                    ),
                    matched_text=matched,
                    suggestions=(f"Use the bare mandative subjunctive ('...that X {verb}...').",),
                )
            )

        for match in _MANDATIVE_NEG_INDICATIVE_RE.finditer(doc.masked_text):
            if any(not (match.end() <= s or match.start() >= e) for s, e in matched_spans):
                continue
            neg_s, neg_e = match.start(1), match.end(2)
            verb = match.group(2)
            matched_spans.append((match.start(), match.end()))
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=neg_s,
                    end=neg_e,
                    message=(
                        f"Indicative negative '{doc.raw_text[neg_s:neg_e]}' in mandative 'that'-clause; "
                        f"use bare negative subjunctive 'not {verb}'."
                    ),
                    matched_text=doc.raw_text[neg_s:neg_e],
                    suggestions=(f"not {verb}",),
                )
            )

        for match in _MANDATIVE_CLAUSE_RE.finditer(doc.masked_text):
            c_start, c_end = match.start(1), match.end(1)
            if any(not (match.end() <= s or match.start() >= e) for s, e in matched_spans):
                continue
            # Do not flag non-mandative epistemic "important/essential to note that ..."
            if "note" in doc.masked_text[match.start() : match.start(1)].lower():
                continue
            # Distinguish epistemic "suggest" (inanimate empirical subjects: "results/outcomes suggest that ...")
            # from mandative "suggest" (human/institutional actors recommending action).
            trigger_head = doc.masked_text[match.start() : match.start(1)].strip().lower()
            if trigger_head.startswith("suggest"):
                pre_window = doc.masked_text[max(0, match.start() - 55) : match.start()]
                pre_words = [m.group(0).lower() for m in _WORD_SPAN_RE.finditer(pre_window)]
                while pre_words and pre_words[-1] in _PRE_TRIGGER_ADVERBS:
                    pre_words.pop()
                if pre_words and pre_words[-1] in _EPISTEMIC_SUGGEST_SUBJECTS:
                    continue
            clause_slice = doc.masked_text[c_start:c_end]
            words = list(_WORD_SPAN_RE.finditer(clause_slice))
            if len(words) < 2:
                continue
            for idx, w_match in enumerate(words):
                if idx == 0 and w_match.group(0).lower() not in {"it", "he", "she", "this", "that"}:
                    continue
                if idx > 4:
                    break
                w_low = w_match.group(0).lower()
                if w_low in _SINGULAR_MODIFIER_SKIP or (w_low in ALL_AUX and w_low not in _INDICATIVE_BE_HAVE):
                    if w_low not in _INDICATIVE_BE_HAVE and w_low != "not":
                        break
                    continue
                if w_low == "to":
                    break
                stem = _indicative_stem(w_low)
                if stem is None:
                    continue
                # Guard against plural nouns (e.g., "that the results indicate"):
                # skip if the immediately following word is already a bare verb or auxiliary.
                if idx + 1 < len(words):
                    nxt_low = words[idx + 1].group(0).lower()
                    if nxt_low in COMMON_BASE_VERBS or nxt_low in ALL_AUX:
                        continue
                abs_start = c_start + w_match.start()
                abs_end = c_start + w_match.end()
                matched_word = doc.raw_text[abs_start:abs_end]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message=(
                            f"Indicative verb '{matched_word}' in mandative 'that'-clause; "
                            f"use bare subjunctive '{stem}'."
                        ),
                        matched_text=matched_word,
                        suggestions=(stem,),
                    )
                )
                break

        return diagnostics


class ACAD005LocalizedFalseFriendsIntlRule(Rule):
    metadata = RuleMetadata(
        code="ACAD005",
        family=RuleFamily.ACAD,
        title="Localized Philippine Lexical False Friends in International Prose",
        default_severity=Severity.WARNING,
        summary=(
            "Honored in local profiles; flagged in 'academic-intl' for localized PhEng terms or "
            "false friends ('masteral', 'take up', 'batchmate', 'fill up [form]', 'based from', 'salvage')."
        ),
        rationale=(
            "Lexicographical research by Bautista (1997) and Salazar (2014, 2015 OED updates) documents "
            "authentic Philippine English lexical items and semantic shifts. While valid locally, terms "
            "like 'masteral', 'batchmate', 'fill up [form]', 'based from', and 'salvage' (PhEng: summary "
            "execution vs. international: rescue) are routinely revised or misread in international journals."
        ),
        linguistic_basis="Philippine English lexicography (OED codification) vs. international journal intelligibility.",
        agent_directive=(
            "For international peer-reviewed venues, kindly revise localized Philippine lexical forms "
            "(e.g., `masteral` -> `master's`, `take up` -> `pursue`, `based from` -> `based on`, `fill up` -> `fill out`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (1997). The lexicon of Philippine English. In M. L. S. Bautista (Ed.), English is an Asian Language: The Philippine Context. Macquarie Library.",
            "Salazar, D. (2015). Philippine English in the Oxford English Dictionary. OED World English Updates.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("Participants taking up masteral degrees filled up a survey based from local norms.",),
        examples_good=("Participants pursuing master's degrees completed a survey based on local norms.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="CHED Purposive Communication (World Englishes): International Lexical Intelligibility",
        deped_goal="Adapt localized Philippine lexical items cleanly when addressing international peer-reviewed readerships.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_INTL_FALSE_FRIENDS_PATTERNS,
            message_template=(
                "Localized Philippine English term '{matched}' may be revised for international journals."
            ),
        )
        for pattern, message, suggestions in _INTL_CONTEXTUAL_FALSE_FRIENDS:
            for match in pattern.finditer(doc.masked_text):
                s, e = match.start(1), match.end(1)
                matched = doc.raw_text[s:e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=s,
                        end=e,
                        message=message,
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


RULES: tuple[Rule, ...] = (
    ACAD001OverBoosterRule(),
    ACAD002InformalityLeakageRule(),
    ACAD003LocalizedThesisLexicogrammarRule(),
    ACAD004MandativeSubjunctiveRule(),
    ACAD005LocalizedFalseFriendsIntlRule(),
)
