"""AI-prose detox and distributional stylometry rules (AI001-AI007) with PhEng > AI-Slop precedence."""

from __future__ import annotations

import re

from pheng_compiler.models import DepEdPillar, Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns
from pheng_compiler.stylometry import analyze_stylometry
from pheng_compiler.voice_model import analyze_voice_drift, load_voice_weights

_REWRITE_HYPE_HINT: tuple[str, ...] = (
    "Drop this Western hype metaphor and rewrite the sentence directly around the concrete fact or mechanism.",
)
_REWRITE_WARMUP_HINT: tuple[str, ...] = (
    "Omit decorative warm-up framing and start directly with the concrete claim.",
)

# Under PhEng > AI-Slop precedence, legitimate formal PhEng metadiscourse frame markers
# (e.g., "it is important to note that", "it is worth noting that", "furthermore", "moreover")
# are strictly excluded.
_CLICHE_MAP: dict[str, tuple[str, ...]] = {
    "delve into": ("examine", "review"),
    "delved into": ("examined", "reviewed"),
    "delving into": ("examining", "reviewing"),
    "rich tapestry": _REWRITE_HYPE_HINT,
    "tapestry of": _REWRITE_HYPE_HINT,
    "in today's fast-paced world": _REWRITE_WARMUP_HINT,
    "in today's digital age": _REWRITE_WARMUP_HINT,
    "in the context of modern": _REWRITE_WARMUP_HINT,
    "in an era of": _REWRITE_WARMUP_HINT,
    "when it comes to": _REWRITE_WARMUP_HINT,
    "it is easy to assume": _REWRITE_WARMUP_HINT,
    "ever-evolving landscape": _REWRITE_HYPE_HINT,
    "beacon of": _REWRITE_HYPE_HINT,
    "symphony of": _REWRITE_HYPE_HINT,
    "unlock the full potential": _REWRITE_HYPE_HINT,
    "harness the power of": ("use", "apply"),
    "embark on a journey": _REWRITE_HYPE_HINT,
    "transformative journey": _REWRITE_HYPE_HINT,
    "cutting-edge": ("modern", "current", "advanced"),
    "paradigm shift": _REWRITE_HYPE_HINT,
    "foster a culture of": ("encourage", "support"),
    "seamless integration": ("direct integration",),
    "game-changer": _REWRITE_HYPE_HINT,
    "game changer": _REWRITE_HYPE_HINT,
    "testament to": _REWRITE_HYPE_HINT,
    "navigate the complexities": ("address the requirements",),
    "navigating the complexities": ("handling the requirements",),
    "realm of": ("field of", "area of"),
    "without further ado": _REWRITE_WARMUP_HINT,
    "let's dive in": _REWRITE_WARMUP_HINT,
    "dive into": ("examine", "review"),
    "unpack this": ("explain this clearly",),
    "double-edged sword": _REWRITE_HYPE_HINT,
    "at the end of the day": ("ultimately",),
    "play an important role in": ("contribute substantially to", "support"),
    "plays an important role in": ("contributes substantially to", "supports"),
    "play a crucial role in": ("strongly influence",),
    "plays a crucial role in": ("strongly influences",),
    "plays a pivotal role in": ("strongly shapes",),
    "highlights the importance of": ("shows the value of", "underscores the need for"),
    "highlight the importance of": ("show the value of", "point to the need for"),
    "underscores the importance of": ("shows the value of", "points to the need for"),
    "cannot be overstated": _REWRITE_HYPE_HINT,
    "embrace digital transformation": ("adopt digital tools", "modernize operations"),
    "seamless connections": ("direct connections", "reliable transfers"),
    "seamless experience": ("consistent experience",),
    "at its core": _REWRITE_HYPE_HINT,
    "earn its keep": _REWRITE_HYPE_HINT,
    "refuses to stay quiet": _REWRITE_HYPE_HINT,
    "quietly loses": _REWRITE_HYPE_HINT,
    "head-on": _REWRITE_HYPE_HINT,
    "from first principles": _REWRITE_HYPE_HINT,
    "opens the door to": ("enables", "allows"),
}
_CLICHE_PATTERNS = compile_phrase_patterns(_CLICHE_MAP)

_RHETORICAL_CONTRAST_RE: tuple[tuple[re.Pattern[str], tuple[str, ...]], ...] = (
    (
        re.compile(
            r"\b(?:(?:it|that|this|there)['’]s|is|was|are|were)\s+not\s+[^.!?\n]{2,65}?"
            r"(?:\s*(?:—|--|;|\.\s+)\s*|,\s+)(?:it|this|that|they)\s*(?:is|['’]s|are|['’]re|was|were)\b",
            re.IGNORECASE,
        ),
        ("State the claim directly without the negative-parallelism formula ('not X—it is Y').",),
    ),
    (
        re.compile(
            r"\b(?:isn['’]t|aren['’]t|wasn['’]t|weren['’]t)\s+[^.!?\n]{2,65}?"
            r"(?:\s*(?:—|--|;|\.\s+)\s*|,\s+)(?:it|this|that|they)\s*(?:is|['’]s|are|['’]re|was|were)\b",
            re.IGNORECASE,
        ),
        ("State the claim directly without the negative-parallelism formula.",),
    ),
    (
        re.compile(
            r"\b(?:isn['’]t|aren['’]t|wasn['’]t|weren['’]t|is\s+not|are\s+not|was\s+not|were\s+not)\s+"
            r"(?:just|only|merely|simply)\s+[^.!?\n]{2,55}?"
            r"\s*(?:—|--|;)\s*(?:[^.!?\n]{0,30}?,\s*)?(?:it|this|that|they)\s+[A-Za-z]+\b",
            re.IGNORECASE,
        ),
        ("State both qualities or capabilities directly without staged em-dash contrast scaffolding.",),
    ),
    (
        re.compile(
            r"\b(?:shouldn['’]t|should\s+not|mustn['’]t|must\s+not|cannot|can['’]t)\s+be\s+[^.!?\n]{2,65}?"
            r"(?:\s*(?:—|--|;|\.\s+)\s*|,\s+)(?:it|this|that|they)\s+(?:should|must|can)\s+be\b",
            re.IGNORECASE,
        ),
        ("State the intended goal directly without the 'should not be X; it should be Y' contrast.",),
    ),
    (
        re.compile(
            r"\bnot\s+(?:just|only|merely|simply)\s+[^.!?\n]{2,55}?"
            r"(?:,\s*but\s+(?:also\s+)?|[—\-;]+\s*(?:it|this|they)\s+)",
            re.IGNORECASE,
        ),
        ("Use direct coordination ('both X and Y' or 'X as well as Y') instead of the formulaic contrast.",),
    ),
    (
        re.compile(
            r"\b(?:doesn['’]t|does\s+not|don['’]t|do\s+not)\s+(?:just|merely|only)\s+[^.!?\n]{2,55}?"
            r"(?:\s*(?:—|--|;)\s*|,\s*(?:it|this|they)\s+)",
            re.IGNORECASE,
        ),
        ("State both actions directly using plain coordination.",),
    ),
    (
        re.compile(
            r"\bless\s+about\s+[^.!?\n]{2,45}?\s+and\s+more\s+about\b",
            re.IGNORECASE,
        ),
        ("State the primary focus directly without the binary contrast template.",),
    ),
    (
        re.compile(
            r"\b(?:is|was|are|were)\s+not\s+[^.!?\n,;]{2,55}?,\s+but\s+(?:the\s+|a\s+|an\s+|rather\s+)?[A-Za-z]+",
            re.IGNORECASE,
        ),
        ("State the positive focus directly without the binary 'not X, but Y' contrast.",),
    ),
    (
        re.compile(
            r"\b(?:did|does|do)\s+not\s+[^.!?\n]{2,70}?\.\s+(?:It|This|That|They)\s+[A-Za-z]+\b",
            re.IGNORECASE,
        ),
        ("State the origin or actual cause directly instead of negating a strawman first.",),
    ),
    (
        re.compile(
            r"\bmore\s+than\s+just\s+[A-Za-z][^.!?\n]{2,40}\b",
            re.IGNORECASE,
        ),
        ("Name the concrete function or role directly.",),
    ),
    (
        re.compile(
            r"\b(?:many\s+people\s+assume|people\s+often\s+(?:think|assume)|"
            r"contrary\s+to\s+(?:popular\s+belief|common\s+misconception)|"
            r"is\s+often\s+mistaken\s+for)\b",
            re.IGNORECASE,
        ),
        ("Remove the unprompted strawman misconception and state the concrete claim directly.",),
    ),
    (
        re.compile(
            r"\bfar\s+from\s+being\s+(?:just|merely|simply|a\s+simple)\b",
            re.IGNORECASE,
        ),
        ("Drop the phantom-foil negation and rewrite the sentence around what the subject actually does.",),
    ),
    (
        re.compile(
            r"\brather\s+than\s+(?:merely|simply|just)\s+[A-Za-z]+",
            re.IGNORECASE,
        ),
        ("Discard the strawman contrast and state the positive mechanism directly.",),
    ),
    (
        re.compile(
            r"\bunlike\s+(?:generic|traditional|typical|conventional)\s+"
            r"(?:approaches|solutions|tools|methods|models)\s+that\s+(?:merely|simply|only|just)\b",
            re.IGNORECASE,
        ),
        ("Omit the generic phantom foil and describe the concrete behavior directly.",),
    ),
)

_BRITISH_SPELLING_MAP: dict[str, tuple[str, ...]] = {
    "colour": ("color",),
    "colours": ("colors",),
    "favour": ("favor",),
    "favours": ("favors",),
    "favoured": ("favored",),
    "favouring": ("favoring",),
    "favourable": ("favorable",),
    "behaviour": ("behavior",),
    "behaviours": ("behaviors",),
    "behavioural": ("behavioral",),
    "organise": ("organize",),
    "organises": ("organizes",),
    "organised": ("organized",),
    "organising": ("organizing",),
    "organisation": ("organization",),
    "realise": ("realize",),
    "realises": ("realizes",),
    "realised": ("realized",),
    "realising": ("realizing",),
    "centre": ("center",),
    "centres": ("centers",),
    "programme": ("program",),
    "programmes": ("programs",),
    "analyse": ("analyze",),
    "analysed": ("analyzed",),
    "analysing": ("analyzing",),
    "travelling": ("traveling",),
    "cancelled": ("canceled",),
    "modelling": ("modeling",),
    "labelling": ("labeling",),
    "signalling": ("signaling",),
    "focussed": ("focused",),
    "focussing": ("focusing",),
    "fulfil": ("fulfill",),
    "fulfilment": ("fulfillment",),
    "skilful": ("skillful",),
    "defence": ("defense",),
    "offence": ("offense",),
    "catalogue": ("catalog",),
    "neighbour": ("neighbor",),
    "neighbours": ("neighbors",),
    "neighbouring": ("neighboring",),
    "labour": ("labor",),
    "honour": ("honor",),
    "honoured": ("honored",),
    "prioritise": ("prioritize",),
    "prioritised": ("prioritized",),
    "prioritising": ("prioritizing",),
    "recognise": ("recognize",),
    "recognised": ("recognized",),
    "recognising": ("recognizing",),
    "metre": ("meter",),
    "metres": ("meters",),
    "litre": ("liter",),
    "litres": ("liters",),
    "kilometre": ("kilometer",),
    "kilometres": ("kilometers",),
    "whilst": ("while",),
    "emphasise": ("emphasize",),
    "emphasises": ("emphasizes",),
    "emphasised": ("emphasized",),
    "emphasising": ("emphasizing",),
    "summarise": ("summarize",),
    "summarises": ("summarizes",),
    "summarised": ("summarized",),
    "summarising": ("summarizing",),
    "minimise": ("minimize",),
    "minimises": ("minimizes",),
    "minimised": ("minimized",),
    "minimising": ("minimizing",),
    "maximise": ("maximize",),
    "maximises": ("maximizes",),
    "maximised": ("maximized",),
    "maximising": ("maximizing",),
    "standardise": ("standardize",),
    "standardises": ("standardizes",),
    "standardised": ("standardized",),
    "standardising": ("standardizing",),
    "normalise": ("normalize",),
    "normalises": ("normalizes",),
    "normalised": ("normalized",),
    "normalising": ("normalizing",),
    "criticise": ("criticize",),
    "criticises": ("criticizes",),
    "criticised": ("criticized",),
    "criticising": ("criticizing",),
    "customise": ("customize",),
    "customises": ("customizes",),
    "customised": ("customized",),
    "customising": ("customizing",),
    "visualise": ("visualize",),
    "visualises": ("visualizes",),
    "visualised": ("visualized",),
    "visualising": ("visualizing",),
    "categorise": ("categorize",),
    "categorises": ("categorizes",),
    "categorised": ("categorized",),
    "categorising": ("categorizing",),
    "characterise": ("characterize",),
    "characterises": ("characterizes",),
    "characterised": ("characterized",),
    "characterising": ("characterizing",),
    "apologise": ("apologize",),
    "apologises": ("apologizes",),
    "apologised": ("apologized",),
    "apologising": ("apologizing",),
    "utilised": ("used", "utilized"),
    "utilising": ("using", "utilizing"),
    "towards": ("toward",),
    "grey": ("gray",),
    "cheque": ("check",),
    "cheques": ("checks",),
    "judgement": ("judgment",),
    "judgements": ("judgments",),
    "acknowledgement": ("acknowledgment",),
    "acknowledgements": ("acknowledgments",),
    "artefact": ("artifact",),
    "artefacts": ("artifacts",),
    "learnt": ("learned",),
    "spelt": ("spelled",),
    "practise": ("practice",),
    "practised": ("practiced",),
    "practising": ("practicing",),
    "licence": ("license",),
    "licences": ("licenses",),
    "aeroplane": ("airplane",),
    "aeroplanes": ("airplanes",),
}
_BRITISH_PATTERNS = compile_phrase_patterns(_BRITISH_SPELLING_MAP)

# 'analyses' is a valid US/PhEng plural noun ("corpus analyses"); flag ONLY 3rd-person verb usage.
_BRITISH_ANALYSES_VERB_RE = re.compile(
    r"\b(?:he|she|it|this\s+(?:paper|study|model|compiler|section|chapter|platform|tool|engine|system|framework|service|module|pipeline|script|algorithm|report|article)|"
    r"the\s+(?:paper|study|model|compiler|author|researcher|platform|tool|engine|system|framework|service|module|pipeline|script|algorithm|report|article|review|committee|office|agency|department))\s+(analyses)\b",
    re.IGNORECASE,
)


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
            "Kindly discard the hype metaphor or warm-up filler and rewrite the sentence directly "
            "around the concrete fact rather than swapping words inside the same rhetorical frame."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("Let's delve into the rich tapestry of this policy.",),
        examples_good=("Let us examine how this policy works in practice.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS3-G7-G10 & SHS RWS: Language Use (Directness, Precision & Concrete Expression)",
        deped_goal="State mechanisms and claims directly with concrete vocabulary rather than Western stock hype or filler.",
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
        default_severity=Severity.ERROR,
        summary="Flags repetitive negative-parallelism AI scaffolding ('not X—it is Y', 'not just X, but Y').",
        rationale=(
            "2026 empirical analyses of instruction-tuned LLM prose document rigid, repetitive "
            "negative-parallelism scaffolding that flattens natural expository variation."
        ),
        linguistic_basis="2026 comparative LLM vs. human discourse scaffolding analyses.",
        agent_directive=(
            "Please discard unprompted phantom foils (`not X—it is Y`, `many people assume`, "
            "`far from being merely`) and rewrite the sentence directly around the actual claim."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
        ),
        examples_bad=("The missing piece is not another word list—it is inter-sentence cohesion.",),
        examples_good=("The missing piece is inter-sentence cohesion and clause subordination.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS RWS Q2 & EAPP: Critical Reading, Assertions & Counterclaims",
        deped_goal="Present direct, evidence-grounded claims without staged negative parallelisms or unprompted phantom foils.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        occupied: list[tuple[int, int]] = []
        for pattern, suggestions in _RHETORICAL_CONTRAST_RE:
            for match in pattern.finditer(doc.masked_text):
                start, end = match.start(), match.end()
                if any(not (end <= s or start >= e) for s, e in occupied):
                    continue
                occupied.append((start, end))
                matched = doc.raw_text[start:end]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=start,
                        end=end,
                        message="Formulaic AI negative-parallelism contrast structure detected.",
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
        agent_directive="Kindly convert the British/Commonwealth spelling to Standard Philippine English (US-aligned) orthography.",
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=("Please organise the colour palette for the programme.",),
        examples_good=("Please organize the color palette for the program.",),
        deped_pillar=DepEdPillar.MECHANICS,
        deped_competency="KS2-SHS RWS: Mechanics (Standard Philippine English Orthography)",
        deped_goal="Apply American-aligned Standard Philippine English spelling consistently.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        # Skip verbatim double-quoted titles/quotations (e.g., "Dissertation Acknowledgements in Philippine English.").
        quoted_spans = [
            (m.start(), m.end())
            for m in re.finditer(r'(?:"[^"\n]{3,200}"|“[^”\n]{3,200}”)', doc.raw_text)
        ]

        def _in_quotes(start: int, end: int) -> bool:
            return any(qs <= start and end <= qe for qs, qe in quoted_spans)

        diagnostics = [
            d
            for d in self.scan_phrase_table(
                doc=doc,
                severity=severity,
                entries=_BRITISH_PATTERNS,
                message_template="Non-PhEng British/Commonwealth spelling '{matched}' detected.",
            )
            if not _in_quotes(d.span.start, d.span.end)
        ]
        for match in _BRITISH_ANALYSES_VERB_RE.finditer(doc.masked_text):
            v_start, v_end = match.start(1), match.end(1)
            if _in_quotes(v_start, v_end):
                continue
            matched = doc.raw_text[v_start:v_end]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=v_start,
                    end=v_end,
                    message=f"Non-PhEng British verb spelling '{matched}' detected.",
                    matched_text=matched,
                    suggestions=("analyzes",),
                )
            )
        return diagnostics


class AI004StructuralSlopCadenceRule(Rule):
    metadata = RuleMetadata(
        code="AI004",
        family=RuleFamily.AI,
        title="Structural Rhetorical-Scaffolding Overload",
        default_severity=Severity.WARNING,
        summary=(
            "Flags document-level over-reliance on AI tricolon series, binary antitheses, "
            "and dramatic mid-sentence colon reveals."
        ),
        rationale=(
            "Quantitative stylometric analyses of 2026 instruction-tuned LLM prose show "
            "elevated clustering of symmetrical rule-of-three lists, binary contrasts, "
            "and staged colon reveals across paragraphs."
        ),
        linguistic_basis="Quantitative stylometry of LLM rhetorical scaffolding vs. human expository baselines.",
        agent_directive=(
            "Please break up repetitive tricolon lists, binary `X rather than Y` or `not X, but Y` "
            "antitheses, and dramatic colon reveals into varied sentence structures and direct claims."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
        ),
        examples_bad=(
            "Our method builds, measures, and tests every layer while asking one question: can it win?",
        ),
        examples_good=(
            "Our method evaluates each layer systematically to determine whether the overhead is justified.",
        ),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS3-G9-G10 & SHS RWS: Sentence Variety & Authentic Parallelism",
        deped_goal="Vary clause rhythm naturally instead of clustering symmetrical tricolons, binary antitheses, or dramatic colons.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        stylometry = doc.stylometry if doc.stylometry is not None else analyze_stylometry(doc)
        diagnostics: list[Diagnostic] = []

        # Protect clean DepEd parallel 3-item enumerations when no AI rhetorical scaffolding
        # (antitheses, dramatic colons, or RLHF buzzwords) surrounds them.
        has_scaffolding = bool(
            stylometry.antithesis_matches
            or stylometry.dramatic_colon_matches
            or stylometry.ai_buzzword_matches
        )
        tricolon_overloaded = (
            len(stylometry.tricolon_matches) >= 5
            or (len(stylometry.tricolon_matches) >= 4 and has_scaffolding)
        )
        if tricolon_overloaded and stylometry.tricolon_per_100_words >= 0.65:
            anchor = stylometry.tricolon_matches[3]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=anchor.end,
                    message=(
                        f"Excessive tricolon ('rule-of-three') cadence: "
                        f"{len(stylometry.tricolon_matches)} stacked 3-item series "
                        f"({stylometry.tricolon_per_100_words:.2f} per 100 words)."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "Vary list length or integrate items into natural clauses instead of repeating 3-part series.",
                    ),
                )
            )

        if len(stylometry.antithesis_matches) >= 3:
            anchor = stylometry.antithesis_matches[2]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=anchor.end,
                    message=(
                        f"Repeated binary antithesis scaffolding across body paragraphs "
                        f"({len(stylometry.antithesis_matches)} contrast frames)."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "State the actual mechanism or design claim directly instead of relying on binary contrasts.",
                    ),
                )
            )

        if len(stylometry.dramatic_colon_matches) >= 3:
            anchor = stylometry.dramatic_colon_matches[2]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=anchor.end,
                    message=(
                        f"Repeated dramatic mid-sentence colon reveals across body paragraphs "
                        f"({len(stylometry.dramatic_colon_matches)} instances)."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "Replace staged colon reveals with regular subordination or a direct sentence break.",
                    ),
                )
            )

        return diagnostics


class AI005DistributionalDriftRule(Rule):
    metadata = RuleMetadata(
        code="AI005",
        family=RuleFamily.AI,
        title="Distributional Stylometric Monotony or RLHF Lexical Drift",
        default_severity=Severity.WARNING,
        summary=(
            "Flags whole-document statistical AI signatures without relying on phrase blacklists: "
            "metronomic sentence-length uniformity (low CV), repetitive opener collapse (low entropy), "
            "or dense RLHF buzzword clustering per 100 words."
        ),
        rationale=(
            "Even when a draft avoids every multi-word cliché, instruction-tuned LLMs leave "
            "measurable distributional fingerprints: uniform sentence lengths, repetitive syntactic "
            "openers, and elevated densities of RLHF-overrepresented stance adjectives and verbs."
        ),
        linguistic_basis="Quantitative stylometry and distributional RLHF overrepresentation baselines (2026).",
        agent_directive=(
            "Please redraft the affected paragraphs with varied sentence lengths, distinct sentence "
            "openings, and concrete Standard Philippine English vocabulary rather than clustered buzzwords."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
        ),
        examples_bad=(
            "Our robust, holistic framework leverages meticulous design to foster nuanced interplay across multifaceted realms.",
        ),
        examples_good=(
            "The framework pairs deterministic parsing with explicit corpus citations. Consequently, writers verify each rule directly against primary references.",
        ),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="KS2-G5-G6 & SHS RWS: Sentence Fluency & Concrete Vocabulary",
        deped_goal="Maintain varied sentence lengths, distinct openers, and concrete Standard Philippine English diction.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        stylometry = doc.stylometry if doc.stylometry is not None else analyze_stylometry(doc)
        diagnostics: list[Diagnostic] = []
        para_sents = [s for s in doc.sentences if doc.blocks[s.block_index].kind == "paragraph"]

        if (
            stylometry.body_sentence_count >= 5
            and stylometry.body_word_count >= 40
            and stylometry.sentence_length_cv < 0.20
            and para_sents
        ):
            anchor = para_sents[0]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=para_sents[-1].end,
                    message=(
                        f"Metronomic sentence-length uniformity across {stylometry.body_sentence_count} body "
                        f"sentences (CV={stylometry.sentence_length_cv:.2f} < 0.20)."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "Vary sentence length naturally by combining short clauses and mixing concise claims with subordinate explanations.",
                    ),
                )
            )

        if (
            stylometry.body_sentence_count >= 5
            and stylometry.body_word_count >= 35
            and stylometry.opener_entropy < 0.72
            and para_sents
        ):
            anchor = para_sents[0]
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=para_sents[-1].end,
                    message=(
                        f"Repetitive sentence-opener collapse across {stylometry.body_sentence_count} body "
                        f"sentences (opener_entropy={stylometry.opener_entropy:.2f} < 0.72)."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "Vary sentence openings instead of repeating the same subject or framing starter.",
                    ),
                )
            )

        if (
            len(stylometry.ai_buzzword_matches) >= 4
            and stylometry.ai_buzzword_per_100_words >= 2.2
        ):
            anchor = stylometry.ai_buzzword_matches[3]
            sample_words = ", ".join(sorted({m.text.lower() for m in stylometry.ai_buzzword_matches})[:6])
            diagnostics.append(
                self.make_diagnostic(
                    doc=doc,
                    severity=severity,
                    start=anchor.start,
                    end=anchor.end,
                    message=(
                        f"Elevated RLHF buzzword density: {len(stylometry.ai_buzzword_matches)} markers "
                        f"({stylometry.ai_buzzword_per_100_words:.2f} per 100 words; e.g., {sample_words})."
                    ),
                    matched_text=anchor.text,
                    suggestions=(
                        "Redraft the paragraph with concrete, domain-specific Standard PhEng verbs and nouns instead of clustered buzzwords.",
                    ),
                )
            )

        return diagnostics


class AI006ShallowPatchRule(Rule):
    metadata = RuleMetadata(
        code="AI006",
        family=RuleFamily.AI,
        title="Shallow Synonym-Patch on Rewrite-Required Sentence",
        default_severity=Severity.ERROR,
        summary=(
            "Enforced in multi-turn session or diff-aware checks (`CompileSession`, `pheng-mcp`, "
            "`--prev-draft`) when an agent swaps words inside a previously flagged hype or phantom-foil "
            "sentence instead of genuinely rewriting it."
        ),
        rationale=(
            "Under Goodhart's Law, AI agents optimizing for a passing exit code frequently substitute "
            "synonyms inside the exact same Western hype sentence skeleton rather than discarding the "
            "rhetorical stunt. Comparing revisions against previously flagged rewrite-required sentences "
            "blocks shallow Mad-Libs patches deterministically."
        ),
        linguistic_basis="Anti-reward-hacking revision enforcement for deterministic prose compilation loops.",
        agent_directive=(
            "Kindly discard the previously flagged sentence skeleton and rewrite the idea directly "
            "around the concrete fact rather than swapping a few words."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
        ),
        examples_bad=("Can a quantum volume representation actually carry its own weight? (after failing 'earn its keep')",),
        examples_good=("This study evaluates the circuit overhead and scalability of a 3D quantum volume representation.",),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS EAPP Q1: Summarizing, Paraphrasing & Structural Revision Integrity",
        deped_goal="Revise flagged sentences structurally from first principles rather than swapping surface synonyms.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        # Evaluated across revisions by CompileSession / detect_shallow_patches().
        return []


class AI007CorpusVoiceDriftRule(Rule):
    metadata = RuleMetadata(
        code="AI007",
        family=RuleFamily.AI,
        title="Corpus-Calibrated Statistical AI-Voice Drift",
        default_severity=Severity.WARNING,
        summary=(
            "Flags substantive prose whose overall syntactic and distributional profile scores above "
            "the calibrated AI-voice threshold relative to real Philippine English human corpora "
            "(nominal end-weight, trailing clauses, punctuation cadence, buzzword density, connectors)."
        ),
        rationale=(
            "Rather than relying solely on manual phrase blacklists, a corpus-calibrated logistic model "
            "trained on authentic Philippine institutional, journalistic, and academic prose versus raw "
            "LLM drafts detects subtle AI voice holistically and reports the exact contributing structural signals."
        ),
        linguistic_basis=(
            "Multi-feature corpus contrast between real Philippine English writing (ICE-PHI, Philippine "
            "news/agency/university prose) and instruction-tuned LLM prose distributions."
        ),
        agent_directive=(
            "Please redraft the affected paragraphs using concrete Philippine English nominal end-weight, "
            "explicit logical transitions, and direct factual framing without trailing AI payoff clauses."
        ),
        evidence_tier=EvidenceTier.EMPIRICAL_AI_SLOP_2025_2026,
        citations=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024). Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale. Written Communication, 41(4).",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
            "Hyland, K. (2005). Metadiscourse: Exploring Interaction in Writing. Continuum.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
        ),
        examples_bad=(
            "When it comes to software, many people assume speed matters most—unlocking transformative workflows while allowing teams to scale seamlessly!",
        ),
        examples_good=(
            "Under current deployment constraints, deterministic validation reduces release defects across regional teams.",
        ),
        deped_pillar=DepEdPillar.LANGUAGE_USE,
        deped_competency="SHS RWS & CHED Purposive Communication: Holistic Philippine English Voice Alignment",
        deped_goal="Write in authentic Philippine English cadence with concrete noun endings, explicit transitions, and zero AI padding.",
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        report = doc.voice_drift if doc.voice_drift is not None else analyze_voice_drift(doc)
        if report.body_word_count < 45 or report.body_sentence_count < 2:
            return []
        threshold = float(load_voice_weights().get("threshold", 0.72))
        if report.ai_voice_probability < threshold:
            return []
        para_sents = [s for s in doc.sentences if doc.blocks[s.block_index].kind == "paragraph"]
        if not para_sents:
            return []
        signals = ", ".join(report.top_ai_signals) if report.top_ai_signals else "composite_ai_profile"
        anchor = para_sents[0]
        return [
            self.make_diagnostic(
                doc=doc,
                severity=severity,
                start=anchor.start,
                end=para_sents[-1].end,
                message=(
                    f"Corpus-calibrated AI-voice drift detected (p_ai={report.ai_voice_probability:.2f}, "
                    f"pheng_alignment={report.pheng_alignment}/100; top signals: {signals})."
                ),
                matched_text=anchor.text,
                suggestions=(
                    "Redraft around concrete facts with nominal end-weight, explicit transitions, and zero trailing benefit clauses.",
                ),
            )
        ]


RULES: tuple[Rule, ...] = (
    AI001ClicheDetoxRule(),
    AI002RhetoricalContrastRule(),
    AI003BritishSpellingRule(),
    AI004StructuralSlopCadenceRule(),
    AI005DistributionalDriftRule(),
    AI006ShallowPatchRule(),
    AI007CorpusVoiceDriftRule(),
)
