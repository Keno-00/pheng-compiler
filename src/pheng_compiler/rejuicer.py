"""Research-grounded Standard Philippine English (PhEng) diagnostic-aware voice rejuicer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Iterable

from pheng_compiler.models import Diagnostic, ProfileName, RuleFamily
from pheng_compiler.profiles import get_profile

_FOUNDATION_CITATIONS: tuple[str, ...] = (
    "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
    "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
    "Gonzalez, A. (1983). When does an error become a feature of Philippine English? SEAMEO RELC.",
    "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
    "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
)

# Positive Standard PhEng reframing tips keyed by rule code or rule family for diagnostic-aware recovery.
_CODE_TIPS: dict[str, str] = {
    "AI001": "State mechanisms and causes plainly without Western LLM stock metaphors.",
    "AI002": "Replace staged negative-parallelism (`not X—it is Y`) with direct claims or plain coordination.",
    "AI003": "Use American-aligned Philippine English orthography (`-or`, `-ize`, `-er`, `program`, `defense`).",
    "AI004": "Vary sentence rhythm and list lengths rather than stacking 3-item tricolons or dramatic colon reveals.",
    "AI005": "Redraft monotonous or buzzword-dense paragraphs with varied sentence lengths, distinct openers, and concrete Standard PhEng wording.",
    "AI006": "Discard the previously flagged sentence skeleton completely and rewrite the concrete claim from scratch instead of swapping synonyms.",
    "AI007": "Redraft the paragraph toward real Philippine English cadence: concrete noun endings, explicit transitions, and zero trailing benefit clauses.",
    "PUR001": "Express Filipino pragmatic nuances via pure English periphrasis (`kindly`, `for the meantime`, `reportedly`).",
    "PUR002": "Keep vocabulary monolingual Standard PhEng rather than code-switching into Tagalog.",
    "PUR003": "Open with grounded, respectful Standard PhEng framing rather than cultural caricatures.",
    "DISC001": "Introduce a brief contextual framing sentence before issuing consecutive imperative steps.",
    "DISC003": "Link multi-paragraph sections with explicit PhEng transitions (`In addition`, `However`, `Consequently`).",
    "DISC004": "Synthesize long streaks of bold-lead bullets into tighter cohesive paragraphs.",
    "DISC005": "Combine clipped short sentences through explicit subordination or logical transitions.",
    "DISC006": "Break casual `, so` or bare clausal `so` tails into paced sentences linked by explicit consequence signposts (`Consequently,`, `Thus,`, `Therefore,`).",
    "DISC007": "Revise the second half of the draft so it matches the Standard PhEng discipline of your opening paragraphs.",
    "DISC008": "Break compressed trailing payoff clauses (`while allowing...`, `, enabling...`, `so teams can...`, `, which ensures...`) into paced consequence sentences (`Consequently,`, `Thus,`, `Therefore,`) or land on concrete nouns.",
    "PRAG001": "Soften abrupt directives with courteous PhEng framing (`please`, `kindly`, `it appears that`).",
    "PRAG003": "Expand informal contractions (`do not`, `cannot`, `it is`) in formal and academic registers.",
    "PRAG004": "Close multi-paragraph formal correspondence with a brief courteous line (`Please let us know...`).",
    "PRAG005": "Keep politeness crisp (`kindly` or `please`, not stacked `kindly please`) and avoid stiff archaisms (`as per`).",
    "LEX002": "Pair foreign timezones or imperial units with Philippine Standard Time (`PHT`, `UTC+8`) and metric equivalents.",
    "LEX003": "Prefer crisp Standard PhEng wording (`use`, `currently`, `avail of`) over corporate padding.",
    "LEX004": "Use acrolectal Standard PhEng grammar (`regardless`, `could have`, `cope with`).",
    "LEX005": "Keep uncountable mass nouns singular (`equipment`, `information`, `feedback`, `software`, `research`).",
    "LEX006": "Use standard verb-preposition pairings (`result in`, `discuss`, `emphasize`, `comprise`, `request`).",
    "LEX007": "Avoid double-marked participles or past inflections (`taken care of`, `did not go`, `full-fledged`).",
    "LEX008": "Supply obligatory objects for transitive verbs (`assure you that`, `avail of`, `enable users to`).",
    "LEX009": "Pair `one of the` with a plural noun (`one of the main reasons`), and use `the majority of` for international journals.",
    "TENSE001": "Anchor multi-event sequences with explicit aspectual cues (`has already`, `is still`, `previously`, `afterward`).",
    "TENSE002": "Keep verb tense consistent across coordinate clauses or add an explicit temporal anchor (`earlier ... now`).",
    "TENSE003": "Use accountable evidential phrasing (`reportedly`, `according to`, `data indicate`) without stacked hedges.",
    "TENSE004": "Replace literal Tagalog-to-English transfers (`open the light`, `although ... but`) with idiomatic PhEng.",
    "TENSE005": "Front causal or conditional context (`Because...`, `Given that...`) on long multi-clause sentences.",
    "TENSE006": "Use simple past with definite past times (`submitted yesterday`) and reserve `had` for events preceding another past anchor.",
    "TENSE007": "Reserve `would` for polite requests or conditionals; use direct present/future verbs for factual descriptions.",
    "TENSE008": "Avoid clause-final `only`/`finish already` transfers and pair concessive `even` with `though` or `if`.",
    "ACAD001": "Calibrate scholarly claims with measured hedges (`suggests`, `indicates`, `appears to`) rather than absolute boosters.",
    "ACAD002": "Remove academic informality markers (colloquial fillers, sentence-initial `And`/`But`/`So`, `etc.`, `you`, `!`).",
    "ACAD003": "For international journals, revise local thesis forms (`wherein`, `the researcher`) to `in which` and `this study`/`we`.",
    "ACAD004": "Use the American-aligned bare mandative subjunctive (`recommended that the unit adopt`, `essential that it be`).",
    "ACAD005": "Revise localized Philippine lexical false friends (`masteral`, `take up`, `batchmate`, `fill up`) for international readers.",
}

_FAMILY_FALLBACK_TIPS: dict[RuleFamily, str] = {
    RuleFamily.AI: "Write direct, concrete Standard PhEng without synthetic LLM clichés, British spelling, or repetitive scaffolding.",
    RuleFamily.PUR: "Maintain pure, respectful monolingual Standard PhEng without Taglish particles or cultural caricatures.",
    RuleFamily.DISC: "Structure explanations with explicit transitions, subordinate clauses, and synthesized paragraphs.",
    RuleFamily.PRAG: "Balance courteous PhEng framing with clean register consistency.",
    RuleFamily.LEX: "Apply acrolectal ICE-PHI grammar, standard prepositions, singular mass nouns, and PHT/metric norms.",
    RuleFamily.TENSE: "Keep tense-aspect sequences anchored, idiomatic, and topic-fronted where sentences run long.",
    RuleFamily.ACAD: "Balance hedged empirical claims, formal register discipline, and bare mandative subjunctives.",
}


_PARAGRAPH_REWRITE_CODES: frozenset[str] = frozenset(
    {"AI004", "AI005", "AI007", "DISC003", "DISC004", "DISC005", "DISC007"}
)
_SENTENCE_REWRITE_CODES: frozenset[str] = frozenset(
    {"AI001", "AI002", "AI006", "DISC006", "DISC008", "PUR003", "TENSE001", "TENSE004", "TENSE005", "ACAD001"}
)


def _compute_rewrite_scope(diagnostics: Iterable[Diagnostic]) -> str:
    """Classify whether the agent should make a local edit, rewrite sentences, or redraft paragraphs."""
    diag_list = list(diagnostics)
    if not diag_list:
        return "local_edit"
    codes = {d.code for d in diag_list}
    if codes & _PARAGRAPH_REWRITE_CODES:
        return "rewrite_paragraph"
    structural_hits = sum(
        1 for d in diag_list if d.family in {RuleFamily.AI, RuleFamily.PUR, RuleFamily.DISC}
    )
    if structural_hits >= 3:
        return "rewrite_paragraph"
    if codes & _SENTENCE_REWRITE_CODES:
        return "rewrite_sentence"
    return "local_edit"


def _select_anti_shortcuts(diagnostics: Iterable[Diagnostic], rewrite_scope: str) -> list[str]:
    """Return explicit guardrails blocking lazy LLM patch shortcuts for active diagnostics."""
    codes = {d.code for d in diagnostics}
    rules: list[str] = []
    if codes & {"AI001", "AI006", "ACAD001"}:
        rules.append(
            "Do not Mad-Libs synonym-swap the flagged hype metaphor inside the same sentence; "
            "discard the rhetorical stunt and rewrite the sentence directly around the concrete fact or mechanism."
        )
    if "AI002" in codes:
        rules.append(
            "Do not dodge contrast rules by swapping em-dashes for commas or periods, and never invent "
            "a phantom foil ('not Y', 'many people assume') that the reader never raised."
        )
    if codes & {"AI004", "AI005", "AI007", "DISC004", "DISC005", "DISC007"}:
        rules.append(
            "Do not patch one bullet or slap a stray transition onto clipped or drifting lines; redraft the affected "
            "paragraph from scratch with natural subordination, varied rhythm, and concrete wording."
        )
    if codes & {"DISC001", "PRAG001"}:
        rules.append(
            "Do not merely spray 'Kindly' or 'Please' onto blunt commands or invent decorative warm-up filler; "
            "add context only when it carries a real condition or reason."
        )
    if codes & {"DISC006", "DISC008"}:
        rules.append(
            "Do not reword a trailing benefit or bare `so` tail into another compressed appendage "
            "(`so X can Y`, `while V-ing`, `, which allows...`); split cause and effect into two paced "
            "sentences linked by an explicit consequence signpost (`Consequently,`, `Thus,`, `Therefore,`) "
            "or land on a concrete noun phrase."
        )
    if rewrite_scope != "local_edit":
        rules.append(
            "Omit non-consequential warm-up framing when shared context is already obvious; "
            "front a context clause only if it changes or qualifies the main claim."
        )
    return rules


@dataclass(frozen=True, slots=True)
class RegisterBrief:
    """Compact positive PhEng conditioning anchor for pre-drafting and post-lint recovery."""

    profile: ProfileName
    information_order: str
    voice_principles: tuple[str, ...]
    research_anchors: tuple[str, ...]
    exemplar_bad: str
    exemplar_good: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize full register brief for MCP and JSON CLI output."""
        return {
            "profile": self.profile.value,
            "information_order": self.information_order,
            "voice_principles": list(self.voice_principles),
            "research_anchors": list(self.research_anchors),
            "exemplar_bad": self.exemplar_bad,
            "exemplar_good": self.exemplar_good,
        }

    def to_compact_rejuicer(
        self,
        diagnostics: Iterable[Diagnostic] = (),
    ) -> dict[str, Any]:
        """Return a compact, diagnostic-aware positive voice anchor for recovery loops."""
        diag_list = list(diagnostics)
        rewrite_scope = _compute_rewrite_scope(diag_list)
        payload: dict[str, Any] = {
            "profile": self.profile.value,
            "rewrite_scope": rewrite_scope,
            "information_order": self.information_order,
            "exemplar_good": self.exemplar_good,
        }
        tips = _select_targeted_tips(diag_list)
        if tips:
            payload["targeted_tips"] = tips
        anti_shortcuts = _select_anti_shortcuts(diag_list, rewrite_scope)
        if anti_shortcuts:
            payload["anti_shortcuts"] = anti_shortcuts
        return payload

    def to_human(self) -> str:
        """Render a readable Standard PhEng voice brief for CLI display."""
        lines = [
            f"PhEng Register Brief ({self.profile.value})",
            f"Information Order: {self.information_order}",
            "Voice Principles:",
            *[f"  - {item}" for item in self.voice_principles],
            "Contrastive Example (avoid):",
            f"  {self.exemplar_bad}",
            "Reference Standard PhEng (target):",
            f"  {self.exemplar_good}",
            "Research Anchors:",
            *[f"  - {cit}" for cit in self.research_anchors],
        ]
        return "\n".join(lines)


def _select_targeted_tips(diagnostics: Iterable[Diagnostic], max_tips: int = 4) -> list[str]:
    """Select concise, deduplicated positive reframing tips matching active diagnostics."""
    tips: list[str] = []
    seen: set[str] = set()
    for diag in diagnostics:
        tip = _CODE_TIPS.get(diag.code) or _FAMILY_FALLBACK_TIPS.get(diag.family)
        if tip and tip not in seen:
            seen.add(tip)
            tips.append(tip)
            if len(tips) >= max_tips:
                break
    return tips


REGISTER_BRIEFS: dict[ProfileName, RegisterBrief] = {
    ProfileName.GENERAL: RegisterBrief(
        profile=ProfileName.GENERAL,
        information_order=(
            "Consequential Context (only when a real condition, constraint, or cause changes the claim; "
            "skip decorative warm-up framing when shared context is obvious) -> Direct Claim -> Concrete Noun Landing "
            "-> Paced Consequence (`Consequently,`, `Thus,`, `Therefore,`) when stating a downstream effect. "
            "Never invent unprompted strawman foils (`not Y`) or compressed trailing tails (`so teams can...`, `while allowing...`, `, which ensures...`)."
        ),
        voice_principles=(
            "Front conditional or causal context only when consequential to the claim; otherwise start directly with the point (Schachter & Otanes, 1972).",
            "Break compressed cause-and-effect tails (`while allowing...`, `, enabling...`, `so [NP] can [verb]`, `, which allows...`) into paced sentences with explicit consequence signposts (`Consequently,`, `Thus,`, `Therefore,`) and concrete noun endings (Markey et al., 2024; Hyland, 2005; Gamad et al., 2024).",
            "Distinguish completed (`has already`), ongoing (`is still`), and pending states naturally rather than chaining bare verbs (Bautista, 2004).",
            "Rewrite hype metaphors and phantom-foil contrasts (`not X, but Y`, `many people assume`) from scratch rather than synonym-swapping words (Paech et al., 2026; Shaib et al., 2026).",
        ),
        research_anchors=_FOUNDATION_CITATIONS
        + (
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
            "Park, Jeong, & Kim (EMNLP 2026). Empirical study on English editing and AI detector false positives against non-native academic writing.",
        ),
        exemplar_bad=(
            "Traffic in Manila is not just a car problem—it is an urban planning failure! "
            "Wait muna, let's delve into why commuters suffer po."
        ),
        exemplar_good=(
            "Commuter volume across Metro Manila continues to exceed existing road capacity, "
            "creating severe bottlenecks along major thoroughfares. Although rail lines and busways "
            "have already expanded daily ridership, uneven feeder connections still push many travelers toward "
            "private vehicles. Consequently, targeted last-mile transit upgrades remain a practical priority for urban planners."
        ),
    ),
    ProfileName.FORMAL: RegisterBrief(
        profile=ProfileName.FORMAL,
        information_order=(
            "Context / Reference -> Institutional Action or Finding -> Courteous Next Step. "
            "Expand all contractions, prefer explicit transitions (`thus`, `therefore`), include PHT/metric units, "
            "and close multi-paragraph advisories politely."
        ),
        voice_principles=(
            "Begin with clear situational or memorandum framing before stating institutional directives (Bautista, 2000).",
            "Use full uncontracted forms (`cannot`, `do not`) and established ICE-PHI collocations such as `for your reference` or `avail of` where fitting (Gonzalez, 1983; ICE-PHI, 2004).",
            "Pair any foreign timezones or measurements with Philippine Standard Time (`PHT`, `UTC+8`) and metric units (RA 10535; BP Blg. 8).",
            "Close multi-paragraph advisories with a brief, courteous offer of assistance such as `Please let us know...`.",
        ),
        research_anchors=_FOUNDATION_CITATIONS
        + (
            "Republic Act No. 10535 (2013). The Philippine Standard Time (PST) Act of 2013.",
            "Batas Pambansa Blg. 8 (1978). An Act Defining the Metric System and Its Units.",
        ),
        exemplar_bad=(
            "Obviously, we can't process irregardless forms. Just fill up the portal by 5 PM EST."
        ),
        exemplar_good=(
            "Pursuant to the quarterly audit schedule closing at 5:00 PM PHT (UTC+8) on Friday, the secretariat has already "
            "posted the revised clearance forms for your reference. Offices that have not yet submitted their endorsement "
            "sheets may still avail of the online counter until noon.\n\n"
            "In addition, regional coordinators are currently validating all uploaded attachments for compliance "
            "verification across provincial units. Offices experiencing technical constraints should notify the help desk "
            "prior to the Friday deadline.\n\n"
            "Please let us know if your unit requires any further clarification regarding the updated schedule."
        ),
    ),
    ProfileName.TECHNICAL: RegisterBrief(
        profile=ProfileName.TECHNICAL,
        information_order=(
            "Consequential Precondition or Constraint (omit obvious warm-up framing) -> Exact Mechanism or Procedure -> Verification Outcome. "
            "State causes and steps directly without filler phrases, phantom foils, or unconditioned `would`."
        ),
        voice_principles=(
            "State the environment, constraint, or failure trigger first before giving the fix or command (Schachter & Otanes, 1972).",
            "Explain mechanisms plainly without dramatic colon reveals, stock metaphors, or formulaic negative parallelisms (Shaib et al., 2026).",
            "Keep procedural steps direct and concise while preserving American-aligned PhEng orthography (Bautista, 2000).",
        ),
        research_anchors=(
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
        ),
        exemplar_bad=(
            "This parser isn't just fast—at its core, it unlocks seamless integration from first principles!"
        ),
        exemplar_good=(
            "When an AST node preserves exact character spans, diagnostics map straight back to the source line "
            "without altering code blocks or URLs. Specifically, engineers run `pheng check` against Markdown files "
            "for local rule verification across prose sections. Consequently, verified JSON outputs integrate cleanly "
            "into continuous integration pipelines."
        ),
    ),
    ProfileName.TERSE: RegisterBrief(
        profile=ProfileName.TERSE,
        information_order=(
            "Core Label or Action -> Essential Constraint or Timing. "
            "Keep UI microcopy, slides, and public notices crisp, respectful, and scannable."
        ),
        voice_principles=(
            "Use direct, courteous Standard PhEng phrasing that fits narrow slide or interface space.",
            "Include Philippine Standard Time (`PHT`) or metric labels whenever notices cite time or distance (RA 10535; BP Blg. 8).",
            "Avoid patronizing cultural tropes, redundant politeness stacks, and Western marketing clichés.",
        ),
        research_anchors=(
            "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
            "Republic Act No. 10535 (2013). The Philippine Standard Time (PST) Act of 2013.",
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
        ),
        exemplar_bad=(
            "Mabuhay! Unlock a game-changer experience and avail yourself of our cutting-edge portal now!"
        ),
        exemplar_good=(
            "System maintenance runs from 1:00 AM to 3:00 AM PHT (UTC+8). Please save your draft before logging out."
        ),
    ),
    ProfileName.ACADEMIC: RegisterBrief(
        profile=ProfileName.ACADEMIC,
        information_order=(
            "Consequential Research Scope (omit generic throat-clearing) -> Calibrated Empirical Finding -> "
            "Paced Methodological Consequence (`Consequently,`, `Thus,`, `Therefore,`). "
            "Keep claims hedged, contractions expanded, and Philippine thesis conventions consistent."
        ),
        voice_principles=(
            "Calibrate scholarly claims with measured hedges (`suggests`, `indicates`, `appears to`) and explicit paced consequence transitions (`Thus,`, `Therefore,`, `Consequently,`) rather than compressed trailing clauses or bare `so` (Mojica, 2005; Hyland, 2005; Gamad et al., 2024; Markey et al., 2024).",
            "Maintain formal academic register without informal quantifiers (`a lot of`, `huge`), sentence-initial coordinators (`So`, `But`), `etc.`, exclamation marks, or contractions (Gustilo et al., 2018/2019; Hyland & Jiang, 2017).",
            "Use the bare mandative subjunctive inside recommendation clauses (`recommended that the unit adopt`) (ICE-PHI, 2004; Borlongan, 2022).",
            "Local Philippine thesis conventions such as `wherein`, `majority of`, and third-person `the researcher` remain valid here when applied consistently (Bautista, 2000; Borlongan, 2017).",
        ),
        research_anchors=(
            "Mojica, L. A. (2005). Filipino authors' ways of showing detachment/commitment in their English academic papers. Linguistic Society of the Philippines.",
            "Borlongan, A. M. (2017). Dissertation Acknowledgements in Philippine English. Komaba Journal of English Education.",
            "Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019). Informality in Philippine English Undergraduate Theses.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges in Research Articles. BRU ELT Journal.",
        ),
        exemplar_bad=(
            "This study undeniably proves that a lot of students had huge gains! "
            "It isn't hype—the committee recommended that schools should adopt it."
        ),
        exemplar_good=(
            "Corpus evaluations of Philippine undergraduate theses have already revealed uneven calibration across student drafts; "
            "accordingly, the researcher designed a rubric wherein raters scored hedging and transition clarity separately. "
            "The preliminary scores indicate that explicit discourse modeling improves analytical cohesion. "
            "Consequently, the panel recommended that the department adopt the revised checklist next semester."
        ),
    ),
    ProfileName.ACADEMIC_INTL: RegisterBrief(
        profile=ProfileName.ACADEMIC_INTL,
        information_order=(
            "Consequential Research Scope -> Hedged Empirical Claim -> Generalizable Contribution. "
            "Write for international peer-reviewed copyediting standards without decorative warm-up framing, phantom foils, or localized false friends."
        ),
        voice_principles=(
            "Interactive transitions (`thus`, `therefore`, `consequently`, `however`, `accordingly`) and calibrated hedges (`suggests`, `is consistent with`) keep international research claims paced and grounded rather than compressed into trailing clauses (Hyland, 2005; Mojica, 2005; Gamad et al., 2024; Markey et al., 2024).",
            "Replace localized Philippine thesis markers (`wherein`, `the researcher`, zero-article `majority of`, `masteral`) with international copyediting equivalents (`in which`, `this study`/`we`, `the majority of`, `master's`) (Bautista, 2000; Salazar, 2015; Borlongan, 2017).",
            "Enforce bare mandative subjunctive (`proposed that the framework require`), singular mass nouns (`research`, `equipment`), zero contractions, and zero informalities (ICE-PHI, 2004; Hyland & Jiang, 2017).",
            "Eliminate synthetic LLM contrast scaffolding, tricolon clusters, and rhetorical colon reveals (Shaib et al., 2026).",
        ),
        research_anchors=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Salazar, D. (2015). Philippine English in the Oxford English Dictionary. OED World English Updates.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges in Research Articles. BRU ELT Journal.",
            "Park, Jeong, & Kim (EMNLP 2026). Empirical study on English editing and AI detector false positives against non-native academic writing.",
        ),
        exemplar_bad=(
            "The researcher built a model wherein baseline hype is defeated head-on: "
            "it 100% proves that every metric improves!"
        ),
        exemplar_good=(
            "Uncalibrated certainty claims frequently trigger editorial revision in peer-reviewed venues. "
            "To address this gap, this study has evaluated an interactive rubric in which reviewers scored metadiscourse "
            "balance across methods and discussion sections; overall, the results indicate that structured hedging clarifies "
            "empirical scope. Accordingly, the authors recommend that future benchmark suites include multi-variety baselines."
        ),
    ),
}


def get_register_brief(profile: str | ProfileName = ProfileName.GENERAL) -> RegisterBrief:
    """Resolve a profile name or enum into its positive PhEng RegisterBrief."""
    cfg = get_profile(profile)
    return REGISTER_BRIEFS[cfg.name]


def build_diagnostic_rejuicer(
    profile: str | ProfileName,
    diagnostics: Iterable[Diagnostic] = (),
) -> dict[str, Any]:
    """Build a compact, diagnostic-aware positive PhEng voice rejuicer payload."""
    return get_register_brief(profile).to_compact_rejuicer(diagnostics=diagnostics)


def register_brief_to_json(profile: str | ProfileName = ProfileName.GENERAL) -> str:
    """Return formatted JSON for a RegisterBrief."""
    return json.dumps(get_register_brief(profile).to_dict(), indent=2, ensure_ascii=False)
