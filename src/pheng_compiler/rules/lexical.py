"""Lexical & grammatical norms rules (LEX002-LEX009), grounded in ICE-PHI and Philippine standards."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

# Researched legitimate Standard Philippine English forms (ICE-PHI / Bautista)
# explicitly whitelisted in local profiles so they are never falsely flagged.
WHITELISTED_PHENG_FORMS: frozenset[str] = frozenset(
    {
        "avail of",
        "for a while",
        "based from",
        "fill up",
        "in the meantime",
        "for the meantime",
        "kindly",
        "for your reference",
        "rest assured",
        "please be advised",
        "majority of",
    }
)

_TIMEZONE_PATTERNS: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(
            r"\b\d{1,2}(?::\d{2})?\s*(?:[aApP][mM])?\s+(?:EST|EDT|PST|PDT|CST|CDT|MST|MDT|AKST|HST)\b"
        ),
        ("Include Philippine Standard Time (PHT / UTC+8) alongside foreign timezones.",),
    ),
)

_IMPERIAL_UNIT_PATTERNS: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(r"\b\d+(?:\.\d+)?\s*(?:degrees?\s+Fahrenheit|Fahrenheit|°\s*F|deg\.?\s*F)\b", re.IGNORECASE),
        ("Provide Celsius (°C) values alongside or instead of Fahrenheit.",),
    ),
    (
        re.compile(r"\b\d+(?:\.\d+)?\s+(?:miles|mph)\b", re.IGNORECASE),
        ("Provide kilometers (km) or km/h alongside or instead of miles/mph.",),
    ),
    (
        re.compile(r"\b\d+(?:\.\d+)?\s*(?:lbs?\.?|pounds|inches|gallons)\b", re.IGNORECASE),
        ("Provide metric equivalents (kg, cm, or liters) alongside imperial units.",),
    ),
)

_PHT_MARKER_RE = re.compile(r"\b(?:PHT|PhST|UTC\+8|GMT\+8)\b")

_WORDINESS_MAP: dict[str, tuple[str, ...]] = {
    "utilize": ("use",),
    "utilizes": ("uses",),
    "utilized": ("used",),
    "utilizing": ("using",),
    "at this point in time": ("at present", "currently", "now"),
    "as of the moment": ("currently", "at present", "at the moment"),
    "in order to": ("to",),
    "due to the fact that": ("because", "since"),
    "avail yourself of": ("avail of", "make use of"),
    "avail themselves of": ("avail of", "make use of"),
    "with regards to": ("regarding", "with regard to"),
}
_WORDINESS_PATTERNS = compile_phrase_patterns(_WORDINESS_MAP)

_NONSTANDARD_GENERAL_MAP: dict[str, tuple[str, ...]] = {
    "irregardless": ("regardless",),
    "could of": ("could have",),
    "should of": ("should have",),
    "would of": ("would have",),
    "alot": ("a lot",),
    "suppose to": ("supposed to",),
    "use to": ("used to",),
}
_NONSTANDARD_GENERAL_PATTERNS = compile_phrase_patterns(_NONSTANDARD_GENERAL_MAP)

# 'cope up with' is documented in colloquial/mesolectal PhEng, but avoided in formal/academic Standard PhEng.
_NONSTANDARD_FORMAL_MAP: dict[str, tuple[str, ...]] = {
    "cope up with": ("cope with", "keep up with"),
    "cope up": ("cope", "keep up"),
}
_NONSTANDARD_FORMAL_PATTERNS = compile_phrase_patterns(_NONSTANDARD_FORMAL_MAP)

_MASS_NOUN_CORE_MAP: dict[str, tuple[str, ...]] = {
    "equipments": ("equipment", "pieces of equipment"),
    "informations": ("information", "details"),
    "furnitures": ("furniture", "pieces of furniture"),
    "advices": ("advice", "recommendations"),
    "feedbacks": ("feedback", "comments"),
    "softwares": ("software", "software tools"),
    "hardwares": ("hardware", "hardware components"),
    "evidences": ("evidence", "pieces of evidence"),
    "datas": ("data", "datasets"),
    "baggages": ("baggage", "bags"),
    "luggages": ("luggage", "bags"),
    "machineries": ("machinery", "machines"),
    "stationeries": ("stationery", "office supplies"),
}
_MASS_NOUN_CORE_PATTERNS = compile_phrase_patterns(_MASS_NOUN_CORE_MAP)

# 'researches' and 'trainings' have partial local PhEng currency; flag only in formal/academic-intl.
_MASS_NOUN_INTL_MAP: dict[str, tuple[str, ...]] = {
    "researches": ("research", "studies"),
    "trainings": ("training", "training sessions"),
}
_MASS_NOUN_INTL_PATTERNS = compile_phrase_patterns(_MASS_NOUN_INTL_MAP)

_PREPOSITION_DIVERGENCE_MAP: dict[str, tuple[str, ...]] = {
    "result to": ("result in",),
    "results to": ("results in",),
    "resulted to": ("resulted in",),
    "resulting to": ("resulting in",),
    "discuss about": ("discuss",),
    "discusses about": ("discusses",),
    "discussed about": ("discussed",),
    "discussing about": ("discussing",),
    "mention about": ("mention",),
    "mentions about": ("mentions",),
    "mentioned about": ("mentioned",),
    "emphasize on": ("emphasize",),
    "emphasizes on": ("emphasizes",),
    "emphasized on": ("emphasized",),
    "emphasizing on": ("emphasizing",),
    "comprise of": ("comprise", "consist of"),
    "comprises of": ("comprises", "consists of"),
    "comprised of": ("composed of", "consisting of"),
}
_PREPOSITION_DIVERGENCE_PATTERNS = compile_phrase_patterns(_PREPOSITION_DIVERGENCE_MAP)

_VERBAL_REDUNDANT_PREP_RE: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(
            r"\b(?:we|they|i|you|he|she|it|please|kindly|to|will|would|should|must|can|may|do|does|did)\s+"
            r"(request(?:s|ed|ing)?\s+for)\b",
            re.IGNORECASE,
        ),
        ("Use transitive 'request' directly without 'for' (e.g., 'request the record').",),
    ),
    (
        re.compile(
            r"\b(?:we|they|i|you|he|she|it|please|kindly|to|will|would|should|must|can|may|do|does|did)\s+"
            r"(stress(?:es|ed|ing)?\s+on)\b",
            re.IGNORECASE,
        ),
        ("Use transitive 'stress' directly without 'on' (e.g., 'stress the need').",),
    ),
)

_IN_BEHALF_OF_PATTERNS = compile_phrase_patterns({"in behalf of": ("on behalf of",)})

_DOUBLE_MARKED_MORPHOLOGY_MAP: dict[str, tuple[str, ...]] = {
    "taken cared of": ("taken care of",),
    "take cared of": ("take care of",),
    "takes cared of": ("takes care of",),
    "taking cared of": ("taking care of",),
    "should had": ("should have",),
    "would had": ("would have",),
    "could had": ("could have",),
    "must had": ("must have",),
    "full-pledged": ("full-fledged",),
    "full pledged": ("full-fledged",),
}
_DOUBLE_MARKED_MORPHOLOGY_PATTERNS = compile_phrase_patterns(_DOUBLE_MARKED_MORPHOLOGY_MAP)

_DID_NOT_PAST_RE = re.compile(
    r"\b(?:did\s+not|didn['’]t)\s+"
    r"(went|saw|took|came|gave|made|wrote|began|ran|knew|found|told|left|sent|"
    r"paid|met|spoke|understood|bought|brought|chose|drove|fell|forgot|grew|"
    r"heard|held|kept|led|lost|meant|rose|sat|sold|spent|stood|taught|thought|threw|wore|won)\b",
    re.IGNORECASE,
)

_MISSING_COMPLEMENT_PATTERNS: tuple[tuple[re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        re.compile(r"\b(assur(?:e|es|ed|ing)\s+that)\b", re.IGNORECASE),
        "Transitive verb 'assure' requires an indirect object before 'that'.",
        ("assure you that", "assure readers that", "ensure that"),
    ),
    (
        re.compile(
            r"\b(avail(?:s|ed|ing)?\s+(?:the|a|an|this|that|these|those|our|your|their))\b",
            re.IGNORECASE,
        ),
        "Standard PhEng 'avail' requires the preposition 'of' before its object.",
        ("avail of the...", "make use of the..."),
    ),
    (
        re.compile(r"\b(enabl(?:e|es|ed|ing)\s+to)\b", re.IGNORECASE),
        "Transitive verb 'enable' requires an object before 'to'.",
        ("enable users to", "allow teams to"),
    ),
    (
        re.compile(r"\b((?:cannot|can['’]t|could\s+not|couldn['’]t)\s+afford)(?=\s*[.,!?;])", re.IGNORECASE),
        "Transitive verb 'afford' is missing its direct object.",
        ("cannot afford it", "cannot afford the cost"),
    ),
    (
        re.compile(
            r"\b((?:did\s+you|hope\s+you|we\s+(?:really\s+)?|they\s+(?:really\s+)?)(?:enjoy|enjoyed))(?=\s*[.!?])",
            re.IGNORECASE,
        ),
        "Transitive verb 'enjoy' is missing its direct object in formal prose.",
        ("enjoy it", "enjoy the event", "enjoy yourself"),
    ),
)

_SINGULAR_PARTITIVE_NOUNS = (
    "reason|factor|issue|problem|challenge|benefit|advantage|feature|goal|objective|"
    "cause|effect|result|finding|method|step|way|option|choice|example|case|area|"
    "country|city|school|university|student|participant|respondent|group|team|member|"
    "leader|company|agency|office|system|tool|model|approach|strategy|policy|program|"
    "project|study|paper|report|source|driver|barrier|metric|component|element|aspect|"
    "part|type|kind|form|rule|metric|principle|criterion|institution|department"
)
_ONE_OF_THE_SINGULAR_RE = re.compile(
    rf"\bone\s+of\s+the\s+(?:[a-z]+\s+){{0,2}}({_SINGULAR_PARTITIVE_NOUNS})\b"
    r"(?=\s*(?:is|was|are|were|has|have|had|can|could|will|would|should|may|might|"
    r"that|which|who|in|of|for|to|on|at|with|behind|from|by|and|or|[.,;!?]))",
    re.IGNORECASE,
)

_ZERO_ARTICLE_MAJORITY_RE = re.compile(
    r"(?<!\bthe\s)(?<!\ba\s)\b(majority\s+of)\b",
    re.IGNORECASE,
)

_LEX_CORPUS_CITATIONS: tuple[str, ...] = (
    "Gonzalez, A. (1983). When does an error become a feature of Philippine English? In R. B. Noss (Ed.), Varieties of English in Southeast Asia (pp. 150-172). SEAMEO RELC.",
    "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
    "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
)


class LEX002UnitLocaleRule(Rule):
    metadata = RuleMetadata(
        code="LEX002",
        family=RuleFamily.LEX,
        title="Uncontextualized US Units or Timezone",
        default_severity=Severity.INFO,
        summary="Advises pairing US-only units/timezones (EST/PST, Fahrenheit/°F, miles, lbs) with PHT/metric.",
        rationale=(
            "Under Philippine statutory standards, the country uses Philippine Standard Time (PHT / UTC+8) "
            "and the metric system. Defaulting silently to US units or EST/PST creates friction for Filipino readers."
        ),
        linguistic_basis="Philippine statutory measurement and timezone conventions.",
        agent_directive="Please include PHT (UTC+8), Celsius, or metric units alongside foreign units or timezones.",
        evidence_tier=EvidenceTier.INSTITUTIONAL_STANDARD,
        citations=(
            "Republic Act No. 10535 (Philippine Standard Time Act of 2013).",
            "Batas Pambansa Blg. 8 (An Act Defining the Metric System and Its Units, Philippines).",
        ),
        examples_bad=("The session starts at 9:00 AM EST when temperatures reach 85 Fahrenheit.",),
        examples_good=("The session starts at 9:00 AM EST (10:00 PM PHT) when temperatures reach 29 °C.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for sent in doc.sentences:
            sent_masked = doc.masked_text[sent.start : sent.end]
            has_local_pht = bool(_PHT_MARKER_RE.search(sent_masked))
            if not has_local_pht:
                for pattern, suggestions in _TIMEZONE_PATTERNS:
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
                                message=f"Uncontextualized non-Philippine timezone '{matched}'.",
                                matched_text=matched,
                                suggestions=suggestions,
                            )
                        )
            for pattern, suggestions in _IMPERIAL_UNIT_PATTERNS:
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
                            message=f"Uncontextualized non-metric unit '{matched}'.",
                            matched_text=matched,
                            suggestions=suggestions,
                        )
                    )
        return diagnostics


class LEX003CorporateWordinessRule(Rule):
    metadata = RuleMetadata(
        code="LEX003",
        family=RuleFamily.LEX,
        title="Stiff Corporate Wordiness",
        default_severity=Severity.INFO,
        summary="Flags bloated expressions ('utilize', 'at this point in time', 'as of the moment', 'with regards to').",
        rationale=(
            "Clear Philippine English replaces padded bureaucratic phrases with crisp words "
            "(and uses standard PhEng 'avail of' rather than awkward 'avail yourself of')."
        ),
        linguistic_basis="Standard Philippine English usage guides and ICE-PHI collocations.",
        agent_directive="Kindly replace the bloated phrase with its crisp Standard Philippine English equivalent.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS,
        examples_bad=("At this point in time, you can utilize this form with regards to your claim.",),
        examples_good=("Currently, you can use this form regarding your claim.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_WORDINESS_PATTERNS,
            message_template="Wordy or non-idiomatic phrasing '{matched}' detected.",
        )


class LEX004GrammaticalNormRule(Rule):
    metadata = RuleMetadata(
        code="LEX004",
        family=RuleFamily.LEX,
        title="Non-Standard Grammatical Form",
        default_severity=Severity.WARNING,
        summary="Flags non-standard errors ('irregardless', 'could of', 'alot'; 'cope up with' in formal/academic).",
        rationale=(
            "While educated Standard PhEng embraces established Philippine norms ('avail of', 'based from', "
            "'for a while'), clear errors like 'irregardless' and 'could of' undermine formal credibility."
        ),
        linguistic_basis="Acrolectal Standard Philippine English grammar vs. non-standard forms (ICE-PHI).",
        agent_directive="Please replace the non-standard form with the educated Standard Philippine English equivalent.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS,
        examples_bad=("Irregardless of the delay, we could of managed to cope up with the load.",),
        examples_good=("Regardless of the delay, we could have managed to cope with the load.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_NONSTANDARD_GENERAL_PATTERNS,
            message_template="Non-standard form '{matched}' detected.",
        )
        if profile.name.value in {"formal", "academic", "academic-intl"}:
            diagnostics.extend(
                self.scan_phrase_table(
                    doc=doc,
                    severity=severity,
                    entries=_NONSTANDARD_FORMAL_PATTERNS,
                    message_template=(
                        "Colloquial PhEng form '{matched}' should be avoided in formal/academic register."
                    ),
                )
            )
        return diagnostics


class LEX005MassNounPluralizationRule(Rule):
    metadata = RuleMetadata(
        code="LEX005",
        family=RuleFamily.LEX,
        title="Uncountable Mass Noun Pluralization",
        default_severity=Severity.WARNING,
        summary=(
            "Flags pluralized uncountable mass nouns ('equipments', 'informations', 'feedbacks', "
            "'softwares'; plus 'researches'/'trainings' in formal and academic-intl)."
        ),
        rationale=(
            "Corpus investigations of ICE-PHI and Philippine English codification document frequent "
            "count-noun regularization of mass nouns ('equipments', 'informations', 'advices'). While "
            "'researches' and 'trainings' have partial local currency, acrolectal formal and international "
            "registers keep uncountable nouns singular."
        ),
        linguistic_basis="Mass/count noun subcategorization in ICE-PHI and Philippine English usage studies.",
        agent_directive=(
            "Kindly keep uncountable mass nouns singular (e.g., `equipment`, `information`, `feedback`, "
            "`software`, or `pieces of equipment`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS
        + (
            "Salazar, D. (2015). Philippine English in the Oxford English Dictionary. OED World English Updates.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("The laboratory purchased new equipments and collected feedbacks.",),
        examples_good=("The laboratory purchased new equipment and collected feedback.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_MASS_NOUN_CORE_PATTERNS,
            message_template="Uncountable mass noun '{matched}' should remain singular in Standard PhEng.",
        )
        if profile.name.value in {"formal", "academic-intl"}:
            diagnostics.extend(
                self.scan_phrase_table(
                    doc=doc,
                    severity=severity,
                    entries=_MASS_NOUN_INTL_PATTERNS,
                    message_template=(
                        "Pluralized mass noun '{matched}' is avoided in formal and international academic registers."
                    ),
                )
            )
        return diagnostics


class LEX006PrepositionalCollocationRule(Rule):
    metadata = RuleMetadata(
        code="LEX006",
        family=RuleFamily.LEX,
        title="Non-Standard Prepositional Collocation",
        default_severity=Severity.WARNING,
        summary=(
            "Flags non-standard verb-preposition pairings ('result to', 'discuss about', 'emphasize on', "
            "'comprise of', verbal 'request for') while preserving whitelisted PhEng 'based from' and 'avail of'."
        ),
        rationale=(
            "Bautista (2000) and ICE-PHI document recurring prepositional divergences in Philippine English. "
            "Whereas 'avail of' and local 'based from' are established whitelisted PhEng collocations, "
            "'result to', 'discuss about', 'emphasize on', and 'comprise of' weaken formal and international rigor."
        ),
        linguistic_basis="Prepositional collocation norms in ICE-PHI and Standard Philippine English.",
        agent_directive=(
            "Please replace the non-standard verb-preposition pairing with its acrolectal equivalent "
            "(e.g., `result in`, `discuss`, `emphasize`, `comprise`, or transitive `request`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=_LEX_CORPUS_CITATIONS
        + (
            "Bautista, M. L. S., & Bolton, K. (Eds.). (2008). Philippine English: Linguistic and Literary Perspectives. Hong Kong University Press.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("The delay will result to errors when we discuss about the budget.",),
        examples_good=("The delay will result in errors when we discuss the budget.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_PREPOSITION_DIVERGENCE_PATTERNS,
            message_template="Non-standard prepositional collocation '{matched}' detected.",
        )
        for pattern, suggestions in _VERBAL_REDUNDANT_PREP_RE:
            for match in pattern.finditer(doc.masked_text):
                s, e = match.start(1), match.end(1)
                matched = doc.raw_text[s:e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=s,
                        end=e,
                        message=f"Redundant preposition in transitive verb phrase '{matched}'.",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        if profile.name.value in {"formal", "academic-intl"}:
            diagnostics.extend(
                self.scan_phrase_table(
                    doc=doc,
                    severity=severity,
                    entries=_IN_BEHALF_OF_PATTERNS,
                    message_template="Prefer standard formal preposition 'on behalf of' over '{matched}'.",
                )
            )
        return diagnostics


class LEX007DoubleMarkedMorphologyRule(Rule):
    metadata = RuleMetadata(
        code="LEX007",
        family=RuleFamily.LEX,
        title="Double-Marked Participle or Past Inflection",
        default_severity=Severity.ERROR,
        summary=(
            "Flags double-marked verbal morphology and spelling calques ('taken cared of', 'should had', "
            "'did not went', 'full-pledged')."
        ),
        rationale=(
            "Philippine English descriptive grammars document double past/participle marking on "
            "phrasal verbs ('taken cared of') and auxiliary constructions ('did not went', 'should had'), "
            "which remain clear grammatical errors across all educated registers."
        ),
        linguistic_basis="Verbal inflection and passive participle norms in Standard Philippine English.",
        agent_directive=(
            "Please correct the double-marked inflection to its standard form "
            "(e.g., `taken care of`, `should have`, `did not go`, or `full-fledged`)."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Borlongan, A. M. (2011). A Grammar of the Verb in Philippine English. De La Salle University.",
            "Salazar, D. (2015). Philippine English in the Oxford English Dictionary. OED World English Updates.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("All pending requests have already been taken cared of.",),
        examples_good=("All pending requests have already been taken care of.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_DOUBLE_MARKED_MORPHOLOGY_PATTERNS,
            message_template="Double-marked morphology or non-standard form '{matched}' detected.",
        )
        for match in _DID_NOT_PAST_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start() : match.end()]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(),
                    end=match.end(),
                    message=f"Double past marking in '{matched}'; use the base verb after 'did not'.",
                    matched_text=matched,
                    suggestions=("Replace the past-tense verb after 'did not' with its base form.",),
                )
            )
        return diagnostics


class LEX008MissingTransitiveComplementRule(Rule):
    metadata = RuleMetadata(
        code="LEX008",
        family=RuleFamily.LEX,
        title="Transitive Verb Missing Obligatory Complement",
        default_severity=Severity.WARNING,
        summary=(
            "Flags transitive verbs used without obligatory objects or prepositions ('assure that', "
            "'avail the promo', 'enable to', bare 'cannot afford')."
        ),
        rationale=(
            "Bautista (2000, 2008) documents the intransitive use of transitive verbs such as 'afford', "
            "'assure', and 'enjoy' in colloquial Philippine English. In educated written PhEng, supplying "
            "the direct or indirect object (and 'of' after 'avail') preserves grammatical completeness."
        ),
        linguistic_basis="Verb transitivity and argument structure in ICE-PHI and Standard Philippine English.",
        agent_directive=(
            "Kindly supply the required complement for the transitive verb "
            "(e.g., `assure you that`, `avail of the`, `enable users to`, or `cannot afford it`)."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Bautista, M. L. S., & Bolton, K. (Eds.). (2008). Philippine English: Linguistic and Literary Perspectives. Hong Kong University Press.",
        ),
        examples_bad=("We assure that clients may avail the discount.",),
        examples_good=("We assure you that clients may avail of the discount.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for pattern, message, suggestions in _MISSING_COMPLEMENT_PATTERNS:
            for match in pattern.finditer(doc.masked_text):
                s, e = match.start(1), match.end(1)
                matched = doc.raw_text[s:e]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=s,
                        end=e,
                        message=f"{message} ('{matched}')",
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


class LEX009PartitiveAndArticleNormRule(Rule):
    metadata = RuleMetadata(
        code="LEX009",
        family=RuleFamily.LEX,
        title="Partitive Number Agreement and 'majority of' Article Norm",
        default_severity=Severity.WARNING,
        summary=(
            "Flags singular nouns after 'one of the' ('one of the main reason is...'); honors zero-article "
            "'majority of' locally while flagging it in 'academic-intl'."
        ),
        rationale=(
            "ICE-PHI analyses (Bautista, 2000, 2008; Borlongan & Lim, eWAVE) document both singular head "
            "drift after 'one of the' and stabilized zero-article 'majority of'. Standard PhEng requires "
            "plural nouns after 'one of the', while zero-article 'majority of' is accepted locally and "
            "revised to 'the majority of' for international journals."
        ),
        linguistic_basis="Partitive concord and quantifier article distribution in ICE-PHI and eWAVE.",
        agent_directive=(
            "Please use a plural noun after `one of the` (e.g., `one of the main reasons`), and use "
            "`the majority of` when writing for international peer-reviewed journals."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Bautista, M. L. S., & Bolton, K. (Eds.). (2008). Philippine English: Linguistic and Literary Perspectives. Hong Kong University Press.",
            "Borlongan, A. M., & Lim, J. H. (2020). Philippine English profile. Electronic World Atlas of Varieties of English (eWAVE 3.0).",
        ),
        examples_bad=("This is one of the main reason for the delay.",),
        examples_good=("This is one of the main reasons for the delay.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for match in _ONE_OF_THE_SINGULAR_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start() : match.end()]
            noun = match.group(1)
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=match.start(),
                    end=match.end(),
                    message=f"Partitive 'one of the' requires a plural noun instead of singular '{noun}'.",
                    matched_text=matched,
                    suggestions=(f"Pluralize '{noun}' after 'one of the'.",),
                )
            )
        if profile.name.value == "academic-intl":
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


RULES: tuple[Rule, ...] = (
    LEX002UnitLocaleRule(),
    LEX003CorporateWordinessRule(),
    LEX004GrammaticalNormRule(),
    LEX005MassNounPluralizationRule(),
    LEX006PrepositionalCollocationRule(),
    LEX007DoubleMarkedMorphologyRule(),
    LEX008MissingTransitiveComplementRule(),
    LEX009PartitiveAndArticleNormRule(),
)
