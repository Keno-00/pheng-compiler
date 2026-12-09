"""DepEd Patterns of Development, Joos Speech Styles, and SHS/EAPP Genre Blueprints."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pheng_compiler.models import (
    DepEdPillar,
    DevelopmentPattern,
    JoosSpeechStyle,
    ProfileName,
)
from pheng_compiler.profiles import get_profile


@dataclass(frozen=True, slots=True)
class PatternBlueprint:
    """Cognitive structural plan for one of DepEd SHS's Eight Patterns of Development."""

    pattern: DevelopmentPattern
    title: str
    deped_competency: str
    macro_moves: tuple[str, ...]
    preferred_signals: tuple[str, ...]
    anti_patterns: tuple[str, ...]
    exemplar: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "pattern": self.pattern.value,
            "title": self.title,
            "deped_competency": self.deped_competency,
            "macro_moves": list(self.macro_moves),
            "preferred_signals": list(self.preferred_signals),
            "anti_patterns": list(self.anti_patterns),
            "exemplar": self.exemplar,
        }


@dataclass(frozen=True, slots=True)
class GenreBlueprint:
    """Structural blueprint for Philippine SHS Practical Research, EAPP, and Institutional Genres."""

    genre: str
    title: str
    recommended_profile: ProfileName
    joos_style: JoosSpeechStyle
    deped_source: str
    required_sections: tuple[str, ...]
    style_mandates: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "genre": self.genre,
            "title": self.title,
            "recommended_profile": self.recommended_profile.value,
            "joos_style": self.joos_style.value,
            "deped_source": self.deped_source,
            "required_sections": list(self.required_sections),
            "style_mandates": list(self.style_mandates),
        }


PATTERN_BLUEPRINTS: dict[DevelopmentPattern, PatternBlueprint] = {
    DevelopmentPattern.NARRATION: PatternBlueprint(
        pattern=DevelopmentPattern.NARRATION,
        title="Narration (Chronological Recount & Process Sequence)",
        deped_competency="DepEd KS2 (G4-G6) & SHS Reading and Writing Skills Q1",
        macro_moves=(
            "1. Orientation / Context Frame (who, when, where)",
            "2. Ordered Sequence of Events with Explicit Temporal Anchors",
            "3. Paced Outcome or Resolution",
        ),
        preferred_signals=("First,", "Next,", "Subsequently,", "Meanwhile,", "Previously,", "Finally,"),
        anti_patterns=(
            "Flattened simple-past sequences lacking aspectual or time anchors (TENSE001)",
            "Unmotivated past/present tense shifts across clauses (TENSE002)",
        ),
        exemplar=(
            "The research team distributed the printed questionnaires on Monday morning. "
            "Next, class advisers collected the completed sheets before dismissal. "
            "Subsequently, the analysts encoded every response into the central spreadsheet."
        ),
    ),
    DevelopmentPattern.DESCRIPTION: PatternBlueprint(
        pattern=DevelopmentPattern.DESCRIPTION,
        title="Description (Concrete Spatial, Functional, or Technical Detail)",
        deped_competency="DepEd KS2 (G4 Enumeration-Description) & SHS RWS Q1",
        macro_moves=(
            "1. Controlling Topic Sentence identifying the subject",
            "2. Ordered Concrete Attributes (one job per sentence, S-LV-C / S-TV-DO clarity)",
            "3. Explicit Lexical Reiteration linking properties cleanly",
        ),
        preferred_signals=("Specifically,", "In addition,", "Moreover,", "Overall,"),
        anti_patterns=(
            "Stacked hyphenated pre-modifiers before head nouns (DISC009)",
            "Parenthetical cargo-dumps stuffing attributes inside brackets (DISC009)",
        ),
        exemplar=(
            "The learning center occupies two adjoining rooms on the second floor. "
            "The first room houses twenty desktop stations for independent reading exercises. "
            "In addition, the second room provides modular tables for small-group peer review."
        ),
    ),
    DevelopmentPattern.DEFINITION: PatternBlueprint(
        pattern=DevelopmentPattern.DEFINITION,
        title="Definition (Technical, Operational, & Expanded Classification)",
        deped_competency="DepEd Grade 10 Q4 (Technical & Operational Definitions) & SHS RWS Q1",
        macro_moves=(
            "1. Term + General Class (Genus)",
            "2. Distinguishing Mechanism or Characteristics (Differentia)",
            "3. Operational Scope or Concrete Measure inside the current context/study",
        ),
        preferred_signals=("Specifically,", "In this study,", "Operationally,", "For instance,"),
        anti_patterns=(
            "Vague poetic metaphors ('rich tapestry') replacing genus + differentia (AI001)",
            "Unintroduced specialized acronyms on first mention (MECH005)",
        ),
        exemplar=(
            "Lexical reiteration is a cohesive device that repeats a key head noun across adjacent sentences. "
            "In this study, lexical reiteration is measured as the share of consecutive sentence pairs that "
            "retain at least one shared content stem."
        ),
    ),
    DevelopmentPattern.EXEMPLIFICATION_CLASSIFICATION: PatternBlueprint(
        pattern=DevelopmentPattern.EXEMPLIFICATION_CLASSIFICATION,
        title="Exemplification and Classification (Systematic Grouping & Cases)",
        deped_competency="DepEd SHS Reading and Writing Skills Q1",
        macro_moves=(
            "1. Superordinate Category Statement naming the total count or criterion",
            "2. Clean Enumeration Sentence or Standalone Class Sentences with Lexical Reiteration",
            "3. Concrete Illustrative Cases without 'etc.'",
        ),
        preferred_signals=("For example,", "For instance,", "Specifically,", "Additionally,", "Furthermore,"),
        anti_patterns=(
            "Independent clauses tacked onto the end of a long enumeration (DISC009)",
            "Over-fragmented bold-lead bullet streaks without prose synthesis (DISC004)",
            "Vague 'etc.' or 'and so on' tails in academic prose (ACAD002)",
        ),
        exemplar=(
            "The compiler organizes rules under four DepEd composition pillars. "
            "The four pillars are organization, coherence and cohesion, language use, and mechanics. "
            "For example, paragraph unity belongs under organization, whereas subject-verb concord belongs under mechanics."
        ),
    ),
    DevelopmentPattern.COMPARISON_CONTRAST: PatternBlueprint(
        pattern=DevelopmentPattern.COMPARISON_CONTRAST,
        title="Comparison and Contrast (Point-by-Point or Block Evaluation)",
        deped_competency="DepEd KS2-3 (G5, G7) & SHS RWS Q1",
        macro_moves=(
            "1. Shared Criterion or Basis of Comparison",
            "2. Point A / Similarity with Balanced Parallel Structure",
            "3. Direct Contrast via 'However,' or 'Conversely,' (never staged phantom foils)",
        ),
        preferred_signals=("Similarly,", "Likewise,", "However,", "In contrast,", "Conversely,", "On the other hand,"),
        anti_patterns=(
            "Formulaic 'not just X—it is Y' or phantom-foil negations (AI002)",
            "Double-marked 'although ..., but' calques (TENSE004)",
        ),
        exemplar=(
            "Local Philippine university theses permit conventions such as third-person self-reference "
            "and the connector 'wherein'. Conversely, international peer-reviewed journals routinely "
            "revise those forms to 'this study' and 'in which' for broader readability."
        ),
    ),
    DevelopmentPattern.CAUSE_EFFECT: PatternBlueprint(
        pattern=DevelopmentPattern.CAUSE_EFFECT,
        title="Cause and Effect (Topic-Fronted Cause -> Paced Consequence)",
        deped_competency="DepEd KS2-3 (G5, G7-G8) & SHS RWS Q1",
        macro_moves=(
            "1. Fronted Causal Condition or Empirical Driver",
            "2. Explicit Sentence Boundary (never compressed trailing '-ing' or bare 'so' tails)",
            "3. Paced Consequence Sentence introduced by 'Consequently,' / 'Therefore,' / 'Thus,'",
        ),
        preferred_signals=("Because...", "Given that...", "Consequently,", "Therefore,", "Thus,", "As a result,"),
        anti_patterns=(
            "Trailing participial or 'so teams can...' payoff tails (DISC008)",
            "Colloquial ', so' or bare purpose 'so' in formal/academic prose (DISC006)",
            "Long sentences burying 'because' at the tail (TENSE005)",
        ),
        exemplar=(
            "Because distributed reviewers work across separate campuses, informal verbal updates often "
            "omit key audit criteria. Consequently, written checklists standardize evaluation across all sections."
        ),
    ),
    DevelopmentPattern.PROBLEM_SOLUTION: PatternBlueprint(
        pattern=DevelopmentPattern.PROBLEM_SOLUTION,
        title="Problem-Solution (Diagnosis -> Mechanism -> Actionable Outcome)",
        deped_competency="DepEd KS3 (G8) & SHS RWS Q1",
        macro_moves=(
            "1. Concrete Problem Statement grounded in observed evidence",
            "2. Mechanism or Proposed Intervention (plain verbs, unpacked clauses)",
            "3. Expected Operational Outcome in Concrete Nominal Form",
        ),
        preferred_signals=("However,", "To address this gap,", "Specifically,", "Consequently,", "In addition,"),
        anti_patterns=(
            "Hype buzzwords ('transformative', 'seamless', 'empower') replacing mechanisms (AI005)",
            "Brusque unframed imperative walls (DISC001, PRAG001)",
        ),
        exemplar=(
            "Manual copyediting catches surface spelling errors, yet it rarely exposes sentence-level "
            "cohesion drift across multi-page reports. To address this gap, automated AST checks inspect "
            "transition roles and subject-verb proximity before final review. As a result, editors spend "
            "more time evaluating substantive arguments."
        ),
    ),
    DevelopmentPattern.PERSUASION: PatternBlueprint(
        pattern=DevelopmentPattern.PERSUASION,
        title="Persuasion (Evidence-Grounded Claim, Counterclaim, & Mandative Policy)",
        deped_competency="DepEd KS3 (G10 Claims & Assertions) & SHS RWS Q2 (Critical Reading & Position Papers)",
        macro_moves=(
            "1. Clear Policy, Fact, or Value Claim (calibrated stance, zero over-boosting)",
            "2. Supporting Empirical or Institutional Evidence",
            "3. Fair Counterclaim and Measured Rebuttal",
            "4. Actionable Recommendation using Bare Mandative Subjunctive",
        ),
        preferred_signals=("Evidence indicates that", "Admittedly,", "However,", "Accordingly,", "The panel recommends that"),
        anti_patterns=(
            "Dogmatic absolutes ('undeniably proves', '100% guarantees') (ACAD001, LANG001)",
            "Strawman 'many people assume' foils (AI002) or British 'should' mandatives (ACAD004)",
        ),
        exemplar=(
            "Pilot scores indicate that explicit paragraph-unity rubrics improve student revision quality. "
            "Admittedly, structured checklists require additional class time during the first quarter. "
            "However, reduced grading ambiguity offsets that initial investment. Accordingly, the curriculum "
            "committee recommends that teachers adopt the four-pillar rubric across Grade 11 sections."
        ),
    ),
}


GENRE_BLUEPRINTS: dict[str, GenreBlueprint] = {
    "shs_bound_thesis": GenreBlueprint(
        genre="shs_bound_thesis",
        title="Senior High School Bound Thesis (Practical Research 1 & 2 / Inquiries, Investigations, and Immersion)",
        recommended_profile=ProfileName.ACADEMIC,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="DepEd SHS Applied Track: Practical Research 1 (Qualitative), Practical Research 2 (Quantitative), & 3I",
        required_sections=(
            "Title Page & Abstract (Purpose, Design, Respondents, Findings, Conclusion)",
            "Chapter 1: Background of the Study, Statement of the Problem (SOP), Conceptual/Theoretical Framework, Scope and Delimitation, Significance of the Study, Definition of Terms (Conceptual & Operational)",
            "Chapter 2: Review of Related Literature and Studies (Synthesized, never patch-paraphrased)",
            "Chapter 3: Research Methodology (Design, Locale, Respondents & Sampling, Research Instrument, Data Gathering Procedure, Statistical Treatment / Thematic Analysis)",
            "Chapter 4: Presentation, Analysis, and Interpretation of Data",
            "Chapter 5: Summary of Findings, Conclusions, and Recommendations (bare mandative subjunctive)",
        ),
        style_mandates=(
            "Honor local Philippine thesis conventions ('the researcher(s)', 'wherein', 'majority of') consistently in local bound submissions while keeping zero contractions and zero informalities.",
            "State SOP sub-questions cleanly with parallel grammatical structure (MECH004).",
            "Anchor Chapter 1 Background and Chapter 4 Interpretations with calibrated hedges ('suggests', 'indicates', 'findings revealed') rather than dogmatic certainty (ACAD001).",
            "Use the bare mandative subjunctive in Chapter 5 Recommendations ('recommended that the school administer...').",
        ),
    ),
    "concept_paper": GenreBlueprint(
        genre="concept_paper",
        title="EAPP Concept Paper (Definition, Explication, & Clarification)",
        recommended_profile=ProfileName.ACADEMIC,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="DepEd SHS EAPP Quarter 1: Writing a Concept Paper",
        required_sections=(
            "Introduction & Rationale (Concrete problem gap without Western hype)",
            "Project / Concept Description (Formal + Operational Definition)",
            "Methodology / Implementation Plan",
            "Expected Measurable Outcomes & Significance",
        ),
        style_mandates=(
            "Define core constructs using genus + differentia + operational scope rather than stock metaphors (AI001).",
            "Unpack dense technical compounds into head-noun-first post-modification (DISC009).",
        ),
    ),
    "position_paper": GenreBlueprint(
        genre="position_paper",
        title="EAPP Position Paper (Claim, Evidence, Counterclaim, & Rebuttal)",
        recommended_profile=ProfileName.ACADEMIC,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="DepEd SHS EAPP Quarter 2 & RWS Q2: Position Papers & Evaluative Assertions",
        required_sections=(
            "Introduction & Clear Thesis Stand (Claim of Policy or Value)",
            "Supporting Arguments Backed by Verifiable Evidence",
            "Counterclaims & Fair Rebuttal",
            "Conclusion & Restated Actionable Recommendation",
        ),
        style_mandates=(
            "Distinguish verifiable fact from opinion and reasoned assertion cleanly.",
            "Address real counterarguments via 'Admittedly,' / 'However,' rather than invented phantom foils (AI002).",
        ),
    ),
    "critique_review": GenreBlueprint(
        genre="critique_review",
        title="EAPP Reaction Paper, Article Critique, or Book Review",
        recommended_profile=ProfileName.ACADEMIC,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="DepEd SHS EAPP Quarter 1 & RWS Q2: Critique & Evaluative Statements",
        required_sections=(
            "Bibliographic Identification & Concise Thesis Summary",
            "Objective Evaluation by Explicit Criteria / Critical Approach",
            "Textual Evidence Supporting Assertions and Counterclaims",
            "Balanced Overall Assessment",
        ),
        style_mandates=(
            "Avoid second-person address ('you') and exclamation marks (ACAD002).",
            "Support every evaluative claim with concrete textual evidence.",
        ),
    ),
    "technical_report": GenreBlueprint(
        genre="technical_report",
        title="EAPP Survey, Field, Laboratory, or Engineering Technical Report",
        recommended_profile=ProfileName.TECHNICAL,
        joos_style=JoosSpeechStyle.CONSULTATIVE,
        deped_source="DepEd SHS EAPP Quarter 2: Survey, Field, Laboratory & Scientific Technical Reports",
        required_sections=(
            "Objective & Scope",
            "System / Apparatus / Method",
            "Observed Measurements & Verification Steps",
            "Concrete Recommendations / Next Actions",
        ),
        style_mandates=(
            "Keep procedures direct with clear S-TV-DO steps and present-tense system descriptions.",
            "Prefer metric units and PHT timestamps where relevant; avoid unconditioned 'would' on factual system behavior.",
        ),
    ),
    "office_correspondence": GenreBlueprint(
        genre="office_correspondence",
        title="Philippine Institutional Memorandum, Advisory, & Office Correspondence",
        recommended_profile=ProfileName.FORMAL,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="DepEd SHS RWS Q2: Purposeful Writing for Professions (Office Correspondence)",
        required_sections=(
            "Contextual Reference / Purpose Lead-In",
            "Actionable Guidelines or Compliance Details (PHT / UTC+8 and metric units)",
            "Courteous Philippine Closing Formula ('Please let us know...' / 'Please be guided accordingly.')",
        ),
        style_mandates=(
            "Honor authentic Philippine institutional phrases ('for your reference', 'avail of', 'please be advised') while avoiding archaic 'as per'/'herewith'/'aforementioned' (PRAG005).",
            "Expand all contractions and close multi-paragraph memos courteously (PRAG003, PRAG004).",
        ),
    ),
    "imrad_journal": GenreBlueprint(
        genre="imrad_journal",
        title="International Peer-Reviewed IMRaD Research Manuscript",
        recommended_profile=ProfileName.ACADEMIC_INTL,
        joos_style=JoosSpeechStyle.FORMAL,
        deped_source="CHED Purposive Communication (CMO 20, s. 2013) & DepEd EAPP Bridge",
        required_sections=(
            "Introduction (Gap, Literature Framing, Research Objectives)",
            "Methods (Design, Corpus/Sample, Instruments, Analytical Metrics)",
            "Results (Calibrated Quantitative & Qualitative Findings)",
            "Discussion (Interpretation, Limitations, Bare Mandative Recommendations)",
        ),
        style_mandates=(
            "Preserve DepEd unpacked sentence unity and paced cause-and-effect ('Consequently,', 'Thus,').",
            "Revise localized Philippine thesis markers ('wherein', 'the researcher', 'masteral', 'based from', 'majority of') to international copyediting equivalents (ACAD003, ACAD005).",
        ),
    ),
}


def get_writing_blueprint(
    profile: str | ProfileName = ProfileName.GENERAL,
    pattern: str | DevelopmentPattern | None = None,
    genre: str | None = None,
) -> dict[str, Any]:
    """Return a complete upstream DepEd-PhEng cognitive blueprint for drafting before writing."""
    cfg = get_profile(profile)
    payload: dict[str, Any] = {
        "profile": cfg.name.value,
        "joos_speech_style": cfg.joos_style.value,
        "matatag_text_type": cfg.matatag_text_type,
        "deped_four_pillars": [
            "1. Organization: One controlling idea per paragraph; sentence unity (S-TV-DO / S-LV-C); front consequential context.",
            "2. Coherence and Cohesion: Carry nouns forward via lexical reiteration; use job-tagged transitions without repetition; split cause and effect cleanly.",
            "3. Language Use: Match Joos speech style; stay monolingual Standard PhEng; replace hype and phantom foils with concrete claims and calibrated hedges.",
            "4. Mechanics: Clean sentence boundaries, subject-verb concord, parallelism, bare mandative subjunctives, PHT/metric norms, and introduced acronyms.",
        ],
        "available_patterns": [p.value for p in DevelopmentPattern],
        "available_genres": sorted(GENRE_BLUEPRINTS.keys()),
    }

    if pattern is not None:
        pat_enum = (
            pattern
            if isinstance(pattern, DevelopmentPattern)
            else DevelopmentPattern(pattern.strip().lower())
        )
        payload["pattern_blueprint"] = PATTERN_BLUEPRINTS[pat_enum].to_dict()

    if genre is not None:
        g_key = genre.strip().lower()
        if g_key not in GENRE_BLUEPRINTS:
            valid = ", ".join(sorted(GENRE_BLUEPRINTS.keys()))
            raise ValueError(f"Unknown genre {genre!r}. Valid genres: {valid}")
        payload["genre_blueprint"] = GENRE_BLUEPRINTS[g_key].to_dict()

    return payload


def get_curriculum_map(
    compiler: Any,
    *,
    pillar: str | DepEdPillar | None = None,
    key_stage: str | None = None,
) -> dict[str, Any]:
    """Expose the DepEd curriculum-to-rule mastery knowledge graph for AI agents."""
    rows = compiler.list_rules(pillar=pillar)
    if key_stage is not None:
        ks_needle = key_stage.strip().upper()
        rows = [
            r for r in rows if ks_needle in str(r.get("deped_competency", "")).upper()
        ]

    by_pillar: dict[str, list[dict[str, Any]]] = {p.value: [] for p in DepEdPillar}
    for row in rows:
        p_val = str(row["deped_pillar"])
        by_pillar.setdefault(p_val, []).append(
            {
                "code": row["code"],
                "title": row["title"],
                "deped_competency": row["deped_competency"],
                "deped_goal": row["deped_goal"],
            }
        )

    return {
        "total_rules_matched": len(rows),
        "pillars": by_pillar,
        "patterns_of_development": [p.value for p in DevelopmentPattern],
        "joos_speech_styles": [s.value for s in JoosSpeechStyle],
    }
