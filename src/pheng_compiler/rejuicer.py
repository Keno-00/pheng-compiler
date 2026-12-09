"""Research-grounded Standard Philippine English (PhEng) diagnostic-aware voice rejuicer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Iterable

from pheng_compiler.models import Diagnostic, ProfileName, RuleFamily
from pheng_compiler.profiles import get_profile

_FOUNDATION_CITATIONS: tuple[str, ...] = (
    "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 1-10) and SHS Reading and Writing Skills.",
    "Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",
    "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
    "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
    "Gonzalez, A. (1983). When does an error become a feature of Philippine English? SEAMEO RELC.",
    "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
    "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
    "Biber, D., & Gray, B. (2010). Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. Journal of English for Academic Purposes, 9(1), 2-20.",
    "Martin, I. P. (2014). Philippine English revisited. World Englishes, 33(1), 50-59.",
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
    "DISC009": "Keep one clear job per sentence (DepEd sentence unity): unpack stacked hyphenated modifiers into post-modifying clauses, move long parenthetical lists into a follow-up sentence using explicit noun repetition (`The six profiles are...`), and close enumeration sentences cleanly before starting the next point.",
    "ORG001": "Keep one controlling idea per paragraph (DepEd paragraph unity): move off-topic closing points into a new paragraph or link them back to the topic noun.",
    "COH001": "Anchor sentence-initial demonstratives with a reiterated head noun (`This finding indicates...`, `This measure improves...`).",
    "LANG001": "Replace sweeping unhedged absolutes with verifiable evidence and calibrated framing (`survey data indicate...`).",
    "MECH001": "Fix sentence boundaries by replacing comma splices with periods, semicolons, or coordinators, and attach fragments to main clauses.",
    "MECH002": "Match finite verb number strictly to its grammatical subject across simple and modified noun phrases.",
    "MECH003": "Keep subjects and main verbs close together (`S-TV-DO` / `S-LV-C` clarity) and attach participial openers to human agents.",
    "MECH004": "Keep all coordinated items in a series grammatically parallel (all `-ing` gerunds or all `to`-infinitives).",
    "MECH005": "Spell out specialized acronyms in `Full Name (ACR)` format on first mention in body prose.",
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
    {"AI004", "AI005", "AI007", "DISC003", "DISC004", "DISC005", "DISC007", "ORG001"}
)
_SENTENCE_REWRITE_CODES: frozenset[str] = frozenset(
    {
        "AI001", "AI002", "AI006", "COH001", "DISC006", "DISC008", "DISC009",
        "MECH003", "MECH004", "PUR003", "TENSE001", "TENSE004", "TENSE005", "ACAD001",
    }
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
    if "DISC009" in codes:
        rules.append(
            "Do not leave stacked hyphenated modifiers, parenthetical list dumps, or extra clauses tacked onto "
            "an enumeration sentence. Give each idea one standalone sentence using explicit lexical reiteration "
            "(`The six profiles are...`), head-noun-first post-modification (`standards of...`), or a standalone "
            "additive sentence (`Additionally, ...`)."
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
        """Return a compact, diagnostic-aware DepEd pillar-grouped voice anchor for recovery loops."""
        from pheng_compiler.rules import build_default_registry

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

        if diag_list:
            registry = build_default_registry()
            by_pillar: dict[str, list[dict[str, str]]] = {}
            seen_goals: set[str] = set()
            deped_goals: list[str] = []
            for diag in diag_list:
                pillar_key = diag.deped_pillar.value
                rule = registry.get(diag.code)
                comp = rule.metadata.deped_competency if rule is not None else ""
                goal = rule.metadata.deped_goal if rule is not None else ""
                if goal and goal not in seen_goals:
                    seen_goals.add(goal)
                    deped_goals.append(f"{diag.code} ({pillar_key}): {goal}")
                bucket = by_pillar.setdefault(pillar_key, [])
                if not any(item["code"] == diag.code for item in bucket):
                    bucket.append(
                        {
                            "code": diag.code,
                            "competency": comp,
                            "goal": goal or diag.directive,
                        }
                    )
            payload["by_deped_pillar"] = by_pillar
            if deped_goals:
                payload["deped_goals"] = deped_goals[:5]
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
            "DepEd Paragraph Unity: Topic Sentence (one clear controlling idea) -> Ordered Supporting Sentences "
            "(each with one standalone job, explicit lexical reiteration, and head-noun-first clarity) -> "
            "Supplementary Detail (`Additionally,`) or Paced Consequence (`Consequently,`, `Thus,`, `Therefore,`). "
            "Start continuation paragraphs with `Furthermore,` or `Moreover,`, leave genuinely new sub-topic openings bare, "
            "and never invent strawman foils (`not Y`), stacked hyphenated pre-modifiers, or parenthetical list dumps."
        ),
        voice_principles=(
            "Follow DepEd sentence unity (`S-TV-DO` / `S-LV-C` clarity): give every sentence one clear job, unpack stacked hyphenated modifiers into post-modifying clauses, and move parenthetical lists into a follow-up sentence using explicit noun repetition (`The six profiles are...`) (DepEd K-12/MATATAG; Halliday & Hasan, 1976; Biber & Gray, 2010).",
            "Use job-tagged transitions deliberately: `Additionally,` for a standalone supplementary fact at paragraph end, `Furthermore,`/`Moreover,` for continuing paragraphs (without repeating back-to-back), `Consequently,`/`Thus,`/`Therefore,` for paced cause-and-effect, and a bare opening for a distinct new sub-topic (DepEd Grade 8 Q1M4; Hyland, 2005; Gamad et al., 2024).",
            "Front conditional or causal context only when consequential to the claim, and end key sentences on concrete noun phrases rather than trailing AI benefit clauses (`so teams can...`, `while allowing...`) (Schachter & Otanes, 1972; Markey et al., 2024).",
            "Distinguish completed (`has already`), ongoing (`is still`), and pending states naturally, and rewrite hype metaphors or phantom foils from scratch rather than synonym-swapping words (Bautista, 2004; Paech et al., 2026; Shaib et al., 2026).",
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
            "Commuter volume across Metro Manila exceeds existing road capacity along major thoroughfares. "
            "Although rail lines and busways carry large commuter volumes daily, uneven feeder connections "
            "still push many commuters toward private vehicles. In addition, weak terminal transfers "
            "lengthen morning travel times for outer suburban commuters. Consequently, targeted last-mile "
            "transit upgrades remain a practical priority for urban planners."
        ),
    ),
    ProfileName.FORMAL: RegisterBrief(
        profile=ProfileName.FORMAL,
        information_order=(
            "Context / Reference Topic Sentence -> Ordered Institutional Action or Finding (one clear job per sentence; "
            "explicit lexical reiteration instead of parenthetical dumps) -> Standalone Addition (`Additionally,`) or "
            "Continuation (`In addition,`, `Furthermore,`) -> Courteous Closing. "
            "Expand all contractions, prefer explicit consequence transitions (`thus`, `therefore`, `consequently`), and include PHT/metric units."
        ),
        voice_principles=(
            "Begin each paragraph with a clear topic or memorandum sentence and keep one job per sentence under DepEd paragraph unity (DepEd K-12/MATATAG; Bautista, 2000).",
            "Unpack dense pre-modifiers and parenthetical lists into explicit follow-up sentences with noun repetition, and use full uncontracted forms (`cannot`, `do not`) alongside established ICE-PHI collocations (`for your reference`, `avail of`) (Halliday & Hasan, 1976; Gonzalez, 1983; ICE-PHI, 2004).",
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
            "Pursuant to the quarterly audit schedule closing at 5:00 PM PHT (UTC+8) on Friday, the secretariat "
            "has posted the revised clearance forms for your reference. Offices that have not submitted their "
            "endorsement sheets may avail of the online counter until noon.\n\n"
            "In addition, regional coordinators are validating all uploaded attachments for compliance "
            "verification across provincial units. These coordinators will issue confirmation receipts before "
            "the close of business.\n\n"
            "Please let us know if your unit requires further clarification regarding the updated schedule."
        ),
    ),
    ProfileName.TECHNICAL: RegisterBrief(
        profile=ProfileName.TECHNICAL,
        information_order=(
            "Consequential Precondition or Topic Sentence -> Exact Ordered Mechanism or Step (one clear job per sentence; "
            "unpack parenthetical lists and stacked hyphenated modifiers) -> Standalone Constraint (`Additionally,`) or "
            "Paced Verification Outcome (`Consequently,`). State steps directly without phantom foils or unconditioned `would`."
        ),
        voice_principles=(
            "Follow DepEd procedural/sequence clarity (`First,`, `Second,`, `Finally,`) and keep one distinct technical job per sentence without tacking unrelated constraints onto an enumeration or topic sentence (DepEd K-12/MATATAG; Schachter & Otanes, 1972).",
            "Unpack heavy hyphenated pre-modifier stacks and parenthetical list dumps into crisp post-modifying clauses or a follow-up sentence using explicit noun repetition (Biber & Gray, 2010; Halliday & Hasan, 1976).",
            "Explain mechanisms plainly without dramatic colon reveals, stock metaphors, or formulaic negative parallelisms, while preserving American-aligned PhEng orthography (Bautista, 2000; Shaib et al., 2026).",
        ),
        research_anchors=(
            "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 4-10) and SHS Reading and Writing Skills.",
            "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
            "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
            "Biber, D., & Gray, B. (2010). Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. Journal of English for Academic Purposes, 9(1), 2-20.",
            "Shaib et al. (COLM 2026). Measuring AI 'Slop' in Text.",
        ),
        exemplar_bad=(
            "This parser isn't just fast—at its core, it unlocks seamless integration from first principles!"
        ),
        exemplar_good=(
            "The parser scans Markdown documents and preserves exact character spans for every prose block. "
            "Specifically, these exact spans map diagnostics straight back to the source line without altering "
            "code fences or links. Furthermore, engineers run `pheng check` locally to verify changes before "
            "opening a pull request. Consequently, verified outputs integrate cleanly into release pipelines."
        ),
    ),
    ProfileName.TERSE: RegisterBrief(
        profile=ProfileName.TERSE,
        information_order=(
            "Core Label or Action (`S-TV-DO` / `S-LV-C` clarity) -> Essential Constraint or Timing. "
            "Keep UI microcopy, slides, and public notices crisp, unpacked, respectful, and scannable."
        ),
        voice_principles=(
            "Use direct, clear DepEd-grounded Standard PhEng phrasing (`S-TV-DO` / `S-LV-C`) with one clear purpose per line (DepEd K-12/MATATAG).",
            "Include Philippine Standard Time (`PHT`) or metric labels whenever notices cite time or distance (RA 10535; BP Blg. 8).",
            "Avoid patronizing cultural tropes, dense jargon stacks, redundant politeness stacks, and Western marketing clichés.",
        ),
        research_anchors=(
            "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 1-10) and SHS Reading and Writing Skills.",
            "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
            "Republic Act No. 10535 (2013). The Philippine Standard Time (PST) Act of 2013.",
            "Paech et al. (ICLR 2026). Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models.",
        ),
        exemplar_bad=(
            "Mabuhay! Unlock a game-changer experience and avail yourself of our cutting-edge portal now!"
        ),
        exemplar_good=(
            "Scheduled maintenance runs from 1:00 AM to 3:00 AM PHT (UTC+8). Save your draft before logging out."
        ),
    ),
    ProfileName.ACADEMIC: RegisterBrief(
        profile=ProfileName.ACADEMIC,
        information_order=(
            "DepEd Paragraph Unity & SHS Reading/Writing Organization: Topic Sentence (research scope) -> "
            "Unpacked Empirical Findings (one job per sentence, explicit lexical reiteration, head-noun-first post-modification) -> "
            "Standalone Addition (`Additionally,`) or Paced Methodological Consequence (`Consequently,`, `Thus,`, `Therefore,`). "
            "Open continuation paragraphs with `Furthermore,` or `Moreover,` and leave genuinely new sub-topic openings bare."
        ),
        voice_principles=(
            "Unpack compressed pre-modifiers and parenthetical list dumps into standalone sentences with explicit noun repetition (`The six profiles are...`) and clean enumeration endings (DepEd K-12/MATATAG; Halliday & Hasan, 1976; Biber & Gray, 2010; Martin, 2014).",
            "Calibrate scholarly claims with measured hedges (`suggests`, `indicates`, `appears to`) and explicit paced consequence transitions (`Thus,`, `Therefore,`, `Consequently,`) rather than compressed trailing clauses or bare `so` (Mojica, 2005; Hyland, 2005; Gamad et al., 2024; Markey et al., 2024).",
            "Maintain formal academic register without informal quantifiers (`a lot of`, `huge`), sentence-initial coordinators (`So`, `But`), `etc.`, exclamation marks, or contractions (Gustilo et al., 2018/2019; Hyland & Jiang, 2017).",
            "Use the bare mandative subjunctive inside recommendation clauses (`recommended that the unit adopt`) while honoring local Philippine thesis conventions (`wherein`, `majority of`, `the researcher`) consistently (Bautista, 2000; ICE-PHI, 2004; Borlongan, 2017, 2022).",
        ),
        research_anchors=(
            "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 4-10) and SHS Reading and Writing Skills.",
            "Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",
            "Biber, D., & Gray, B. (2010). Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. Journal of English for Academic Purposes, 9(1), 2-20.",
            "Martin, I. P. (2014). Philippine English revisited. World Englishes, 33(1), 50-59.",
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
            "Corpus evaluations of Philippine senior high school and university theses reveal uneven rubric "
            "calibration across student drafts. Accordingly, the researcher designed a four-pillar rubric wherein "
            "raters scored organization, cohesion, language use, and mechanics across drafts. These rubric scores "
            "indicate that explicit discourse modeling improves analytical clarity across student drafts. "
            "Consequently, the curriculum panel recommended that the department adopt the revised rubric next semester."
        ),
    ),
    ProfileName.ACADEMIC_INTL: RegisterBrief(
        profile=ProfileName.ACADEMIC_INTL,
        information_order=(
            "DepEd Organization & Unpacked Clarity for International Venues: Topic Sentence -> Hedged Empirical Claim "
            "(one job per sentence, explicit lexical reiteration, head-noun-first post-modification) -> Paced Generalizable "
            "Consequence (`Consequently,`, `Thus,`, `Accordingly,`). Align with international copyediting without losing "
            "Filipino information order or reverting to compressed AI pre-modifier stacks."
        ),
        voice_principles=(
            "Keep DepEd sentence unity and unpacked clarity—one clear job per sentence, explicit lexical reiteration, and post-modifying clauses instead of stacked hyphenated pre-modifiers or parenthetical dumps—while meeting international journal standards (DepEd K-12/MATATAG; Halliday & Hasan, 1976; Biber & Gray, 2010; Martin, 2014).",
            "Interactive transitions (`thus`, `therefore`, `consequently`, `however`, `accordingly`, `additionally`) and calibrated hedges (`suggests`, `is consistent with`) keep international research claims paced and grounded rather than compressed into trailing clauses (Hyland, 2005; Mojica, 2005; Gamad et al., 2024; Markey et al., 2024).",
            "Replace localized Philippine thesis markers (`wherein`, `the researcher`, zero-article `majority of`, `masteral`) with international copyediting equivalents (`in which`, `this study`/`we`, `the majority of`, `master's`) (Bautista, 2000; Salazar, 2015; Borlongan, 2017).",
            "Enforce bare mandative subjunctive (`proposed that the framework require`), singular mass nouns (`research`, `equipment`), zero contractions, zero informalities, and zero synthetic LLM contrast scaffolding (ICE-PHI, 2004; Hyland & Jiang, 2017; Shaib et al., 2026).",
        ),
        research_anchors=(
            "Department of Education (DepEd) (2016/2023). K to 12 and MATATAG English Curriculum Guides (Grades 4-10) and SHS Reading and Writing Skills.",
            "Halliday, M. A. K., & Hasan, R. (1976). Cohesion in English. Longman.",
            "Biber, D., & Gray, B. (2010). Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. Journal of English for Academic Purposes, 9(1), 2-20.",
            "Martin, I. P. (2014). Philippine English revisited. World Englishes, 33(1), 50-59.",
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
            "To evaluate these certainty claims, this study tested an interactive rubric in which reviewers "
            "scored metadiscourse balance across methods and discussion sections. Moreover, the evaluation "
            "scores from that rubric indicate that structured hedging clarifies empirical scope without obscuring "
            "causal findings. Accordingly, the authors recommend that future benchmark suites include multi-variety baselines."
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
