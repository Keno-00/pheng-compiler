"""Philippine academic & thesis prose rules (ACAD001-ACAD004), strictly research-backed."""

from __future__ import annotations

import re

from pheng_compiler.models import Diagnostic, EvidenceTier, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig
from pheng_compiler.rules.base import Rule, compile_phrase_patterns

_OVER_BOOSTER_MAP: dict[str, tuple[str, ...]] = {
    "proves beyond doubt": ("strongly suggests", "indicates", "provides evidence that"),
    "proves beyond a shadow of a doubt": ("strongly suggests", "indicates"),
    "undeniably proves": ("strongly indicates", "suggests", "supports the view that"),
    "definitely proves": ("indicates", "suggests", "supports"),
    "conclusively proves": ("indicates", "provides compelling evidence that"),
    "100% confirms": ("is consistent with", "strongly supports"),
    "without any doubt proves": ("strongly suggests", "appears to confirm"),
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
}
_INFORMAL_ACADEMIC_PATTERNS = compile_phrase_patterns(_INFORMAL_ACADEMIC_MAP)

_LOCAL_THESIS_LEXICOGRAMMAR_MAP: dict[str, tuple[str, ...]] = {
    "wherein": ("in which", "where"),
    "the researcher": ("this study", "the author", "we"),
    "the researchers": ("this study", "the authors", "we"),
}
_LOCAL_THESIS_PATTERNS = compile_phrase_patterns(_LOCAL_THESIS_LEXICOGRAMMAR_MAP)

_MANDATIVE_SHOULD_RE = re.compile(
    r"\b(?:recommend|suggest|propose|require|insist|urge|advise)(?:s|ed)?\s+that\s+"
    r"[^.!?\n]{1,60}?\bshould\s+([A-Za-z]+)\b",
    re.IGNORECASE,
)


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
            "Replace the dogmatic certainty booster with calibrated academic hedging such as "
            "'suggests', 'indicates', 'appears to', or 'provides evidence that'."
        ),
        evidence_tier=EvidenceTier.PHENG_LINGUISTICS,
        citations=(
            "Mojica, L. A. (2005). Filipino authors' ways of showing detachment/commitment in their English academic papers. Linguistic Society of the Philippines.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. BRU ELT Journal.",
        ),
        examples_bad=("The survey undeniably proves that the intervention 100% confirms our claim.",),
        examples_good=("The survey findings strongly suggest that the intervention supports our hypothesis.",),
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
        summary="Flags colloquial fillers, vague quantifiers ('a lot of', 'basically'), and exclamation marks in body prose.",
        rationale=(
            "Corpus investigations of Philippine undergraduate theses and ICE-PHI learned writing "
            "identify colloquial quantifiers, conversational hedges, and exclamatory punctuation as "
            "register-breaking informality markers."
        ),
        linguistic_basis="Informality features in Philippine English theses vs. ICE-PHI learned writing.",
        agent_directive=(
            "Replace the informal expression or exclamation mark with precise academic vocabulary "
            "and neutral declarative punctuation."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
        ),
        examples_bad=("Basically, a lot of respondents had huge gains!",),
        examples_good=("Primarily, numerous respondents exhibited substantial gains.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics = self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_INFORMAL_ACADEMIC_PATTERNS,
            message_template="Informal expression '{matched}' weakens academic/thesis register.",
        )
        for sent in doc.sentences:
            if doc.blocks[sent.block_index].kind == "heading":
                continue
            if "!" in sent.text:
                excl_idx = sent.text.find("!")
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
            "For international peer-reviewed publication, replace localized 'wherein' with 'in which' "
            "or 'where', and replace 'the researcher(s)' with 'this study' or 'we'."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Borlongan, A. M. (2017). Dissertation Acknowledgements in Philippine English. Komaba Journal of English Education.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("The researcher designed a framework wherein respondents rated each item.",),
        examples_good=("This study designed a framework in which respondents rated each item.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        return self.scan_phrase_table(
            doc=doc,
            severity=severity,
            entries=_LOCAL_THESIS_PATTERNS,
            message_template=(
                "Localized Philippine thesis phrasing '{matched}' is often revised for international journals."
            ),
        )


class ACAD004MandativeSubjunctiveRule(Rule):
    metadata = RuleMetadata(
        code="ACAD004",
        family=RuleFamily.ACAD,
        title="British Mandative 'should' Drift in Academic Recommendations",
        default_severity=Severity.WARNING,
        summary="Prefers American-aligned bare mandative subjunctive over British 'should' in recommendations.",
        rationale=(
            "ICE-PHI corpus findings confirm that educated Philippine English aligns with American "
            "English mandative subjunctive ('recommended that the unit adopt...') rather than British "
            "periphrastic 'should' ('recommended that the unit should adopt...')."
        ),
        linguistic_basis="ICE-PHI modal and mandative subjunctive distribution.",
        agent_directive=(
            "Omit 'should' inside the mandative 'that'-clause and use the bare subjunctive verb "
            "(e.g., 'recommended that the institution implement...')."
        ),
        evidence_tier=EvidenceTier.CORPUS_NORM,
        citations=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
        ),
        examples_bad=("The committee recommended that the university should revise the rubric.",),
        examples_good=("The committee recommended that the university revise the rubric.",),
    )

    def check(self, doc: ProseDocument, profile: ProfileConfig, severity: Severity) -> list[Diagnostic]:
        diagnostics: list[Diagnostic] = []
        for match in _MANDATIVE_SHOULD_RE.finditer(doc.masked_text):
            matched = doc.raw_text[match.start() : match.end()]
            verb = match.group(1)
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
        return diagnostics


RULES: tuple[Rule, ...] = (
    ACAD001OverBoosterRule(),
    ACAD002InformalityLeakageRule(),
    ACAD003LocalizedThesisLexicogrammarRule(),
    ACAD004MandativeSubjunctiveRule(),
)
