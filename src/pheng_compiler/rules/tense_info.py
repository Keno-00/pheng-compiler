"""Tense, aspect, calques, periphrasis, and Filipino information-structure rules (TENSE001-TENSE008)."""

from __future__ import annotations

import re

from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_MALFORMED_CALQUE_MAP: dict[str, tuple[str, ...]] = {
    "for a while only": ("for the meantime", "briefly", "just for a moment"),
    "open the light": ("turn on the light", "switch on the light"),
    "close the light": ("turn off the light", "switch off the light"),
    "open the computer": ("turn on the computer", "boot up the computer"),
    "close the computer": ("shut down the computer", "turn off the computer"),
    "open the aircon": ("turn on the air conditioner",),
    "close the aircon": ("turn off the air conditioner",),
    "pass the paper already": ("submit the paper now", "please turn in the paper"),
    "repeat again": ("repeat", "say again"),
    "return back": ("return", "go back"),
    "more better": ("much better", "far better"),
    "more easier": ("much easier",),
    "that is why because": ("that is why", "because"),
    "as of now currently": ("currently", "as of now", "at present"),
    "also too": ("also", "as well"),
    "take your lunch already": ("have lunch now", "please take your lunch"),
    "can able to": ("can", "is able to", "are able to"),
    "could able to": ("could", "was able to", "were able to"),
    "in my own opinion, i think": ("in my view,", "I think"),
    "according to me": ("in my view,", "from my perspective,"),
}
_MALFORMED_CALQUE_PATTERNS = compile_phrase_patterns(_MALFORMED_CALQUE_MAP)

_DOUBLE_CONNECTOR_CALQUES: tuple[tuple[re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        re.compile(r"\b(?:although|even\s+though|though)\b[^.!?\n]{3,80}?,\s+but\b", re.IGNORECASE),
        "Double-marked concessive calque ('although ..., but') transfers Tagalog 'kahit ... pero'.",
        ("Remove 'but' when opening with 'although' or 'even though'.",),
    ),
    (
        re.compile(r"\b(?:although|even\s+though)\b[^.!?\n]{3,80}?,\s+yet\b", re.IGNORECASE),
        "Double-marked concessive calque ('although ..., yet') stacks redundant contrast markers.",
        ("Keep either 'although' or 'yet', not both in the same sentence.",),
    ),
    (
        re.compile(r"\bbecause\b[^.!?\n]{3,80}?,\s+so\b(?!\s+that\b)", re.IGNORECASE),
        "Double-marked causal calque ('because ..., so') transfers Tagalog 'kasi ... kaya'.",
        ("Remove 'so' when opening with 'because'.",),
    ),
)

_AWKWARD_EVIDENTIAL_PATTERNS: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(r"\bit\s+is\s+said\s+that\s+maybe\b", re.IGNORECASE),
        ("reportedly,", "it appears that", "according to available updates,"),
    ),
    (
        re.compile(r"\bthey\s+say\s+apparently\b", re.IGNORECASE),
        ("reportedly,", "it appears that"),
    ),
    (
        re.compile(r"\baccording\s+to\s+hearsay\b", re.IGNORECASE),
        ("reportedly,", "unconfirmed reports indicate that"),
    ),
    (
        re.compile(r"\bas\s+what\s+they\s+say\b", re.IGNORECASE),
        ("as noted,", "reportedly,", "as is often noted,"),
    ),
    (
        re.compile(r"\bfor\s+sure\s+maybe\b", re.IGNORECASE),
        ("most likely,", "it appears probable that"),
    ),
    (
        re.compile(r"\balready\s+yet\b", re.IGNORECASE),
        ("already", "not yet"),
    ),
    (
        re.compile(r"\b(?:probably\s+might|might\s+possibly|maybe\s+perhaps|it\s+seems\s+like\s+maybe)\b", re.IGNORECASE),
        ("may", "might", "it appears that", "likely"),
    ),
    (
        re.compile(r"\b(?:as\s+per\s+rumors?|word\s+has\s+it\s+that)\b", re.IGNORECASE),
        ("reportedly,", "unconfirmed reports suggest that"),
    ),
)

_FORMAL_VAGUE_HEARSAY_RE = re.compile(r"\b(?:some\s+say\s+that|they\s+say\s+that)\b", re.IGNORECASE)

_TEMPORAL_SEQUENCE_MARKERS = re.compile(
    r"\b(?:first|then|next|afterward|afterwards|subsequently|earlier|previously|"
    r"already|still|just|yet|recently|currently|meanwhile|finally|eventually|"
    r"before|after|until|once|while|when|by\s+then|so\s+far|prior\s+to|as\s+of\s+now)\b",
    re.IGNORECASE,
)

_TRAILING_ANCHOR_SUBORDINATORS = frozenset(
    {"because", "although", "though", "since", "provided that", "given that", "regarding"}
)

_TENSE_FRAME_WHITELIST_SUBS = frozenset(
    {"if", "when", "whenever", "because", "since", "although", "though", "while", "whereas", "after", "before", "once", "until"}
)

_DEFINITE_PAST_TIME_RE = re.compile(
    r"(?<!\bsince\s)(?<!\bfrom\s)(?<!\buntil\s)(?<!\bthrough\s)"
    r"\b(?:"
    r"yesterday|"
    r"last\s+(?:night|week|month|year|quarter|semester|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"\d+\s+(?:days?|weeks?|months?|years?)\s+ago|"
    r"(?:two|three|four|five|six|seven|eight|nine|ten)\s+(?:days?|weeks?|months?|years?)\s+ago|"
    r"in\s+(?:19\d{2}|20[0-2]\d)"
    r")\b",
    re.IGNORECASE,
)

_PLUPERFECT_ANCHOR_RE = re.compile(
    r"\b(?:before|after|when|already|previously|prior\s+to|by\s+then|earlier|"
    r"until|once|never|ever|since|by\s+the\s+time)\b",
    re.IGNORECASE,
)

_CONDITIONAL_MARKER_RE = re.compile(
    r"\b(?:if|unless|provided|assuming|suppose|whether|whenever|should|otherwise|were\s+to)\b",
    re.IGNORECASE,
)

_UNCONDITIONED_WOULD_RE = re.compile(
    r"\b(?:this|the)\s+(?:study|paper|report|article|section|chapter|system|algorithm|"
    r"model|framework|compiler|method|tool|module|policy|program|project)\s+"
    r"(would\s+(?:aim|examine|present|show|demonstrate|compute|display|indicate|provide|"
    r"evaluate|analyze|investigate|explore|use|require|allow|enable|produce|return|"
    r"generate|handle|process|perform|describe|explain))\b",
    re.IGNORECASE,
)

_ENCLITIC_TRANSFER_PATTERNS: tuple[tuple[re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        re.compile(r"\bonly\b[^.!?\n,;]{1,45}?\bonly\b", re.IGNORECASE),
        "Double-scope 'only ... only' reflects Tagalog 'lang' enclitic transfer.",
        ("Use a single 'only' directly before the phrase it modifies.",),
    ),
    (
        re.compile(r"\b(?:(?:wait|stay|check|try|use|take|send)\s+only|for\s+now\s+only)\b", re.IGNORECASE),
        "Clause-final 'only' reflects Tagalog 'lang/muna' transfer.",
        ("for now", "for the meantime", "just wait briefly"),
    ),
    (
        re.compile(r"\b(?:is|are|was|were)\s+finish\s+already\b", re.IGNORECASE),
        "Missing participle in 'finish already' transfers Tagalog 'tapos na'.",
        ("is already finished", "has already been completed"),
    ),
    (
        re.compile(r"\balso\b[^.!?\n,;]{1,35}?\b(?:as\s+well|too)\b", re.IGNORECASE),
        "Redundant 'also ... as well/too' stacks additive markers (Tagalog 'din/rin' transfer).",
        ("Keep either 'also' or 'as well', not both in the same clause.",),
    ),
    (
        re.compile(
            r"^Even\s+(?:he|she|it|they|we|you|I|the\s+[a-z]+)\s+"
            r"(?:is|are|was|were|has|have|had|did|does|do|can|could|will|would|[a-z]{3,}ed)\b"
            r"[^.!?\n]{1,65}?,\s+",
        ),
        "Bare concessive 'Even <clause>' omits 'though' or 'if' (Tagalog 'kahit' transfer).",
        ("Use 'Even though...' or 'Even if...' to introduce a concessive clause.",),
    ),
)

_TENSE_CITATIONS: tuple[str, ...] = (
    "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
    "Bautista, M. L. S. (2004). The verb in Philippine English: A preliminary analysis of modal would. World Englishes, 23(1), 113-128.",
    "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
)


def _tense_bucket(tense_aspect: str) -> str:
    if tense_aspect.startswith(("past_", "past")):
        return "past"
    if tense_aspect.startswith(("present_", "present")):
        return "present"
    if tense_aspect.startswith(("future_", "future")):
        return "future"
    return "other"


class TENSE001FlattenedAspectRule(Rule):
    metadata = RuleMetadata(
        code="TENSE001",
        family=RuleFamily.TENSE,
        title="Flattened Temporal / Aspectual Sequence",
        default_severity=Severity.WARNING,
        summary=(
            "Flags multi-event sequences lacking explicit aspectual or temporal anchoring "
            "(perfect aspect, 'already', 'still', 'just', 'prior to', 'afterward')."
        ),
        rationale=(
            "Filipino verbs grammaticalize aspect explicitly (completed *na*, ongoing *pa*, recently "
            "completed *katatapos*). Flattening multiple sequential actions into bare unmarked clauses "
            "obscures what has already completed versus what remains ongoing."
        ),
        linguistic_basis=(
            "Contrastive Tagalog/Filipino aspect vs. English tense-aspect periphrasis in Standard PhEng."
        ),
        agent_directive=(
            "To disambiguate event state, kindly use explicit English aspectual auxiliaries (`has already`, "
            "`had previously`, `is still`) or temporal markers (`prior to`, `afterward`, `so far`, `for the meantime`)."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=("The team deployed the patch, updated the schema, and notified users.",),
        examples_good=("The team has already deployed the patch and updated the schema, and will notify users next.",),
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS2-G5-G6: Verb Tenses, Perfect Aspect & Temporal Sequencing",
        deped_goal="Anchor multi-event narrative or state-change sequences with explicit aspectual or temporal cues.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row", "list_item"}:
                continue
            if sent.is_imperative_opening:
                continue
            if len(sent.clauses) < 2 or len(sent.verb_chains) < 3:
                continue
            simple_chains = [
                vc for vc in sent.verb_chains if vc.tense_aspect in {"past_simple", "present_simple"}
            ]
            # Clean timeless present-tense DepEd exposition does not need artificial "has already" padding;
            # flag sequential chains only when past/state-change events are flattened without aspectual anchors.
            has_past_event = any(vc.tense_aspect == "past_simple" for vc in simple_chains)
            has_aspect_marker = bool(_TEMPORAL_SEQUENCE_MARKERS.search(sent.text)) or any(
                vc.has_aspectual_adverb for vc in sent.verb_chains
            )
            has_perfect = any("perfect" in vc.tense_aspect for vc in sent.verb_chains)
            if len(simple_chains) >= 3 and has_past_event and not has_aspect_marker and not has_perfect:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message=(
                            "Multi-clause event sequence uses only bare simple tenses without "
                            "aspectual or temporal anchoring."
                        ),
                        matched_text=sent.text,
                        suggestions=(
                            "Clarify completed vs. ongoing state with perfect aspect or markers "
                            "like 'already', 'previously', 'currently', or 'afterward'.",
                        ),
                    )
                )
        return diagnostics


class TENSE002TenseAspectJumpRule(Rule):
    metadata = RuleMetadata(
        code="TENSE002",
        family=RuleFamily.TENSE,
        title="Unmotivated Tense-Aspect Shift Across Clauses",
        default_severity=Severity.WARNING,
        summary="Flags unexplained past/present shifts across coordinate clauses in the same sentence.",
        rationale=(
            "Because Filipino encodes aspect rather than absolute tense, careless AI drafts or calques "
            "sometimes flip between past and present within one sentence without a temporal anchor."
        ),
        linguistic_basis="Tense sequence consistency and temporal-anchoring norms in Standard PhEng.",
        agent_directive=(
            "Please align verb tense across coordinate clauses, or add an explicit temporal anchor "
            "(e.g., `earlier ... and now`, `since ...`) when a time shift is intentional."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=("The server crashed at midnight, and the monitor restarts without warning.",),
        examples_good=("The server crashed at midnight, and the monitor restarted without warning.",),
        deped_pillar=DepEdPillar.COHERENCE_COHESION,
        deped_competency="KS2-G6 & KS3-G8: Tense Consistency Across Coordinate Discourse",
        deped_goal="Keep verb tenses consistent across coordinate clauses unless an explicit temporal anchor marks a shift.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            if len(sent.clauses) < 2 or _TEMPORAL_SEQUENCE_MARKERS.search(sent.text):
                continue
            if any(c.subordinator in _TENSE_FRAME_WHITELIST_SUBS for c in sent.clauses):
                continue

            clause_buckets: list[str] = []
            for clause in sent.clauses:
                buckets = {
                    _tense_bucket(vc.tense_aspect)
                    for vc in clause.verb_chains
                    if vc.tense_aspect in {"past_simple", "present_simple", "past_progressive", "present_progressive"}
                }
                if len(buckets) == 1:
                    clause_buckets.append(next(iter(buckets)))

            if "past" in clause_buckets and "present" in clause_buckets:
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message="Unanchored shift between past and present tense across coordinate clauses.",
                        matched_text=sent.text,
                        suggestions=(
                            "Keep tense consistent across clauses, or add a temporal anchor ('earlier ... now').",
                        ),
                    )
                )
        return diagnostics


class TENSE003EvidentialPeriphrasisRule(Rule):
    metadata = RuleMetadata(
        code="TENSE003",
        family=RuleFamily.TENSE,
        title="Awkward Evidential / Mirative Calque",
        default_severity=Severity.WARNING,
        summary=(
            "Flags clunky hearsay/mirative calques ('it is said that maybe', 'probably might', "
            "'as what they say', and unattributed 'they say that' in formal/academic prose)."
        ),
        rationale=(
            "Filipino particles like *daw/raw* (hearsay), *pala* (mirative discovery), and *yata* "
            "(epistemic uncertainty) carry rich evidential meaning, while Dayag (2004) shows that "
            "educated Philippine English formal discourse relies on accountable inferential and quotative "
            "attribution rather than stacked hedges or vague unattributed hearsay."
        ),
        linguistic_basis="Cross-linguistic evidentiality and quotative attribution norms (Filipino -> PhEng).",
        agent_directive=(
            "Kindly replace stacked or vague evidential phrasing with accountable Standard PhEng periphrasis "
            "such as `reportedly`, `it appears that`, `as it turns out`, or `according to`."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS
        + (
            "Dayag, D. T. (2004). Evidentiality in Philippine English and Filipino newspaper editorials. Philippine Journal of Linguistics, 35(2), 91-111.",
        ),
        examples_bad=("It is said that maybe the deadline moved, as what they say.",),
        examples_good=("Reportedly, the deadline has moved; it appears the updated schedule starts Monday.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS3-G8-Q2 & G8-G9: Direct/Reported Attribution & Opinion-Marking Signals",
        deped_goal="Attribute claims accountably using Standard Philippine English evidentials rather than stacked hedges or vague rumors.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for pattern, suggestions in _AWKWARD_EVIDENTIAL_PATTERNS:
            for match in pattern.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=f"Awkward or redundant evidential phrasing '{matched}'.",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        if profile.name.value in {"formal", "academic", "academic-intl"}:
            for match in _FORMAL_VAGUE_HEARSAY_RE.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=f"Unattributed vague hearsay '{matched}' weakens formal/academic accountability.",
                        matched_text=matched,
                        suggestions=("according to [source],", "reportedly,", "prior studies suggest that"),
                    )
                )
        return diagnostics


class TENSE004MalformedCalqueRule(Rule):
    metadata = RuleMetadata(
        code="TENSE004",
        family=RuleFamily.TENSE,
        title="Malformed Literal Tagalog-to-English Calque",
        default_severity=Severity.ERROR,
        summary=(
            "Flags literal Tagalog-to-English calques ('open the light', 'for a while only', "
            "'although ..., but', 'because ..., so', 'can able to') and prescribes idiomatic PhEng."
        ),
        rationale=(
            "Literal word-for-word transfers of Tagalog verbs, particles, and paired connectors "
            "(*buksan*, *muna lang*, *kahit ... pero*, *kasi ... kaya*) violate educated Standard PhEng norms."
        ),
        linguistic_basis="Philippine English basilectal/mesolectal calque taxonomy vs. acrolectal standard.",
        agent_directive="Please replace the literal Tagalog calque with educated Standard Philippine English periphrasis.",
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=("Please wait for a while only while I open the computer.",),
        examples_good=("Please wait for the meantime while I turn on the computer.",),
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="DepEd K-12/MATATAG L1-to-L2 Transfer Awareness: Idiomatic English Syntax",
        deped_goal="Express Tagalog semantic and clause relations in idiomatic Standard Philippine English rather than literal calques.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_MALFORMED_CALQUE_PATTERNS,
            message_template="Literal Tagalog-to-English calque '{matched}' detected.",
        )
        for pattern, message, suggestions in _DOUBLE_CONNECTOR_CALQUES:
            for match in pattern.finditer(doc.masked_text):
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=message,
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


class TENSE005BuriedContextAnchorRule(Rule):
    metadata = RuleMetadata(
        code="TENSE005",
        family=RuleFamily.TENSE,
        title="Buried Contextual Anchor (Topic-Comment Structure)",
        default_severity=Severity.WARNING,
        summary=(
            "Flags long multi-clause sentences (26+ words) that bury the causal, conditional, or "
            "topical anchor at the very end."
        ),
        rationale=(
            "Filipino information structure naturally fronts topic, condition, and contextual framing "
            "before the comment. Burying 'because/since/provided that/regarding' at the tail of a long "
            "sentence forces readers to re-parse the whole claim."
        ),
        linguistic_basis="Topic-comment information structure transfer into clear Standard PhEng syntax.",
        agent_directive=(
            "Please front the contextual, causal, or conditional clause (e.g., `Because...`, `Provided that...`, "
            "`Regarding...`) at the start of the sentence, or split into context-first and outcome sentences."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=(
            "You should submit the signed endorsement form and attach the updated budget sheet to the "
            "regional office tomorrow morning before noon because the audit committee requires full verification first.",
        ),
        examples_good=(
            "Because the audit committee requires full verification first, please submit the signed endorsement "
            "form and updated budget sheet to the regional office before noon tomorrow.",
        ),
        deped_pillar=DepEdPillar.ORGANIZATION,
        deped_competency="KS2-G4-G6 & KS3-G9: Complex Sentences, Conditionals & Topic-Comment Fronting",
        deped_goal="Front consequential causal or conditional context before the main claim in long sentences.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            if sent.word_count < profile.min_sentence_len_for_anchor or len(sent.clauses) < 2:
                continue
            clauses = sent.clauses
            while (
                len(clauses) >= 2
                and not clauses[0].verb_chains
                and (
                    clauses[0].text.rstrip().endswith(":")
                    or len(clauses[0].text.split()) <= 3
                )
            ):
                clauses = clauses[1:]
            if len(clauses) < 2:
                continue
            first_clause = clauses[0]
            last_clause = clauses[-1]
            if (
                first_clause.subordinator is None
                and last_clause.subordinator in _TRAILING_ANCHOR_SUBORDINATORS
            ):
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=last_clause.start,
                        end=last_clause.end,
                        message=(
                            f"Long sentence ({sent.word_count} words) buries contextual clause "
                            f"('{last_clause.subordinator}...') at the end."
                        ),
                        matched_text=last_clause.text,
                        suggestions=(
                            f"Front the '{last_clause.subordinator}' context clause at the start of the sentence.",
                        ),
                    )
                )
        return diagnostics


class TENSE006PerfectPastAnchorRule(Rule):
    metadata = RuleMetadata(
        code="TENSE006",
        family=RuleFamily.TENSE,
        title="Present Perfect with Past Anchor or Unanchored Pluperfect",
        default_severity=Severity.WARNING,
        summary=(
            "Flags present perfect paired with definite past time ('has submitted yesterday') "
            "and standalone unanchored pluperfect 'had' used as a formal simple past."
        ),
        rationale=(
            "Corpus studies of World Englishes and ICE-PHI (Yao & Collins, 2012; Borlongan, 2011) "
            "document two distinctive Philippine English tense-aspect transfers: pairing present perfect "
            "with completed past-time adverbials and using past perfect ('had') without a second past "
            "reference point as an elevated past tense."
        ),
        linguistic_basis="Perfect-preterit alternation and past-reference anchoring in ICE-PHI.",
        agent_directive=(
            "Please use simple past with definite past times (`submitted yesterday`) and reserve "
            "past perfect (`had`) for events that occurred prior to another past reference point."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Yao, X., & Collins, P. (2012). The present perfect in World Englishes. World Englishes, 31(3), 386-403.",
            "Borlongan, A. M. (2011). A Grammar of the Verb in Philippine English. De La Salle University.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("The committee has submitted the report yesterday.",),
        examples_good=("The committee submitted the report yesterday.",),
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS2-G5: Simple Past vs. Present Perfect & Past Perfect Reference Anchors",
        deped_goal="Pair definite past times with simple past and anchor past perfect to a secondary past reference.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        has_any_simple_past = any(
            vc.tense_aspect in {"past_simple", "past_passive", "past_progressive"}
            for s in doc.sentences
            for vc in s.verb_chains
        )
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            for clause in sent.clauses:
                clause_masked = doc.masked_text[clause.start : clause.end]
                has_pres_perf = any(
                    vc.tense_aspect in {"present_perfect", "present_perfect_passive"}
                    for vc in clause.verb_chains
                )
                if has_pres_perf:
                    # Strip parenthetical citations before checking definite past years.
                    no_parens = re.sub(r"\([^)]*\)", lambda m: " " * len(m.group(0)), clause_masked)
                    m_past = _DEFINITE_PAST_TIME_RE.search(no_parens)
                    if m_past:
                        diagnostics.append(
                            self.make_diagnostic(
                                doc=doc,
                                severity=severity,
                                start=clause.start,
                                end=clause.end,
                                message=(
                                    f"Present perfect paired with definite past-time anchor "
                                    f"('{m_past.group(0)}') in the same clause."
                                ),
                                matched_text=clause.text,
                                suggestions=(
                                    "Use simple past with definite past times, or remove the past-time adverbial.",
                                ),
                            )
                        )
            # Standalone unanchored pluperfect ("The team had conducted a survey." with no past reference).
            if (
                len(sent.clauses) == 1
                and not has_any_simple_past
                and not _PLUPERFECT_ANCHOR_RE.search(sent.text)
                and any(
                    vc.tense_aspect in {"past_perfect", "past_perfect_passive"}
                    for vc in sent.verb_chains
                )
            ):
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=sent.start,
                        end=sent.end,
                        message=(
                            "Standalone past perfect ('had ...') lacks a secondary past reference point."
                        ),
                        matched_text=sent.text,
                        suggestions=(
                            "Use simple past or present perfect unless contrasting two past events.",
                        ),
                    )
                )
        return diagnostics


class TENSE007UnconditionedModalWouldRule(Rule):
    metadata = RuleMetadata(
        code="TENSE007",
        family=RuleFamily.TENSE,
        title="Unconditioned Modal 'would' Over-Softening",
        default_severity=Severity.WARNING,
        summary=(
            "Flags unconditioned 'would' used to hedge factual expository claims ('This study would examine...') "
            "while preserving polite PhEng requests ('We would appreciate...')."
        ),
        rationale=(
            "Bautista (2004) and Collins, Borlongan, and Yao (2014) document the high frequency of modal "
            "'would' in Philippine English as a general softener. While polite 'would' in requests is authentic "
            "Standard PhEng, unconditioned 'would' on factual descriptions of studies or systems blurs "
            "actual behavior with hypothetical conditions."
        ),
        linguistic_basis="ICE-PHI modal 'would' distribution and diachronic modality patterns.",
        agent_directive=(
            "Please reserve `would` for polite requests or conditional clauses, and use direct present or "
            "future verbs (`examines`, `computes`, `will evaluate`) for factual descriptions."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2004). The verb in Philippine English: A preliminary analysis of modal would. World Englishes, 23(1), 113-128.",
            "Collins, P., Borlongan, A. M., & Yao, X. (2014). Modality in Philippine English: A diachronic study. Journal of English Linguistics, 42(1), 68-88.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=("This study would examine how the algorithm would compute latency.",),
        examples_good=("This study examines how the algorithm computes latency.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS3-G8-G9: Accurate Modality in Factual vs. Hypothetical Discourse",
        deped_goal="Use direct present or future verbs for factual descriptions and reserve 'would' for requests or conditionals.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            if _CONDITIONAL_MARKER_RE.search(sent_masked):
                continue
            for match in _UNCONDITIONED_WOULD_RE.finditer(sent_masked):
                abs_start = sent.start + match.start(1)
                abs_end = sent.start + match.end(1)
                matched = doc.raw_text[abs_start:abs_end]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=abs_start,
                        end=abs_end,
                        message=(
                            f"Unconditioned modal '{matched}' softens a factual statement unnecessarily."
                        ),
                        matched_text=matched,
                        suggestions=(
                            "Replace 'would <verb>' with direct present or future tense for factual descriptions.",
                        ),
                    )
                )
        return diagnostics


class TENSE008EncliticAdverbTransferRule(Rule):
    metadata = RuleMetadata(
        code="TENSE008",
        family=RuleFamily.TENSE,
        title="Tagalog Enclitic Adverb Transfer ('only', 'also', 'already', 'even')",
        default_severity=Severity.WARNING,
        summary=(
            "Flags English adverb placements transferred from Tagalog enclitics ('only ... only', "
            "'wait only', 'is finish already', 'also ... as well', bare concessive 'Even <clause>,')."
        ),
        rationale=(
            "Tagalog enclitics (*lang*, *na*, *din/rin*) and bare concessive *kahit* map into distinctive "
            "non-standard English adverbial positions when transferred directly. Standard PhEng expresses "
            "these scopes with single-position English adverbs and explicit 'even though'/'even if'."
        ),
        linguistic_basis="Contrastive Tagalog enclitic and concessive transfer into Standard PhEng.",
        agent_directive=(
            "Please replace Tagalog-transferred adverbial stacking (`only ... only`, `also ... as well`) "
            "or bare `Even <clause>` with standard single-scope English adverbs and `even though`."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("Even he was tired, he only had two hours only and finished also as well.",),
        examples_good=("Even though he was tired, he had only two hours and finished as well.",),
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS2-G5 & KS3-G8: Adverbial Scope & Subordinating Conjunction Placement",
        deped_goal="Place focusing adverbs cleanly once per scope and pair concessives explicitly ('even though', 'even if').",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            sent_masked = doc.masked_text[sent.start : sent.end]
            for pattern, message, suggestions in _ENCLITIC_TRANSFER_PATTERNS:
                for match in pattern.finditer(sent_masked):
                    abs_start = sent.start + match.start()
                    abs_end = sent.start + match.end()
                    matched = doc.raw_text[abs_start:abs_end]
                    diagnostics.append(
                        self.make_diagnostic(
                            doc=doc,
                            severity=severity,
                            start=abs_start,
                            end=abs_end,
                            message=message,
                            matched_text=matched,
                            suggestions=suggestions,
                        )
                    )
        return diagnostics


RULES: tuple[Rule, ...] = (
    TENSE001FlattenedAspectRule(),
    TENSE002TenseAspectJumpRule(),
    TENSE003EvidentialPeriphrasisRule(),
    TENSE004MalformedCalqueRule(),
    TENSE005BuriedContextAnchorRule(),
    TENSE006PerfectPastAnchorRule(),
    TENSE007UnconditionedModalWouldRule(),
    TENSE008EncliticAdverbTransferRule(),
)
