"""Tense, aspect, calques, periphrasis, and Filipino information-structure rules (TENSE001-TENSE005)."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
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
}
_MALFORMED_CALQUE_PATTERNS = compile_phrase_patterns(_MALFORMED_CALQUE_MAP)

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
)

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
            has_aspect_marker = bool(_TEMPORAL_SEQUENCE_MARKERS.search(sent.text)) or any(
                vc.has_aspectual_adverb for vc in sent.verb_chains
            )
            has_perfect = any("perfect" in vc.tense_aspect for vc in sent.verb_chains)
            if len(simple_chains) >= 3 and not has_aspect_marker and not has_perfect:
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
            "Flags clunky hearsay/mirative calques ('it is said that maybe', 'they say apparently') "
            "and guides toward crisp Standard PhEng periphrasis."
        ),
        rationale=(
            "Filipino particles like *daw/raw* (hearsay), *pala* (mirative discovery), and *yata* "
            "(epistemic uncertainty) carry rich evidential meaning that must be rendered periphrastically "
            "in educated Standard PhEng without stacking redundant hedges."
        ),
        linguistic_basis="Cross-linguistic evidentiality and epistemic modality mapping (Filipino -> PhEng).",
        agent_directive=(
            "Kindly replace stacked or awkward evidential phrasing with crisp Standard PhEng periphrasis "
            "such as `reportedly`, `it appears that`, `as it turns out`, or `according to`."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=("It is said that maybe the deadline moved, as what they say.",),
        examples_good=("Reportedly, the deadline has moved; it appears the updated schedule starts Monday.",),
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
        return diagnostics


class TENSE004MalformedCalqueRule(Rule):
    metadata = RuleMetadata(
        code="TENSE004",
        family=RuleFamily.TENSE,
        title="Malformed Literal Tagalog-to-English Calque",
        default_severity=Severity.ERROR,
        summary=(
            "Flags literal Tagalog-to-English calques ('open the light', 'for a while only', "
            "'pass the paper already', 'repeat again') and prescribes idiomatic PhEng periphrasis."
        ),
        rationale=(
            "Literal word-for-word transfers of Tagalog verbs/particles (*buksan*, *muna lang*, "
            "*ipasa na*) violate educated Standard Philippine English norms."
        ),
        linguistic_basis="Philippine English basilectal/mesolectal calque taxonomy vs. acrolectal standard.",
        agent_directive="Please replace the literal Tagalog calque with educated Standard Philippine English periphrasis.",
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=_TENSE_CITATIONS,
        examples_bad=("Please wait for a while only while I open the computer.",),
        examples_good=("Please wait for the meantime while I turn on the computer.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_MALFORMED_CALQUE_PATTERNS,
            message_template="Literal Tagalog-to-English calque '{matched}' detected.",
        )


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
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind in {"heading", "table_row"}:
                continue
            if sent.word_count < profile.min_sentence_len_for_anchor or len(sent.clauses) < 2:
                continue
            clauses = sent.clauses
            if clauses[0].text.rstrip().endswith(":") and not clauses[0].verb_chains:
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


RULES: tuple[Rule, ...] = (
    TENSE001FlattenedAspectRule(),
    TENSE002TenseAspectJumpRule(),
    TENSE003EvidentialPeriphrasisRule(),
    TENSE004MalformedCalqueRule(),
    TENSE005BuriedContextAnchorRule(),
)
