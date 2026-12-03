"""Research-grounded Standard Philippine English (PhEng) voice rejuicer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from pheng_compiler.models import ProfileName
from pheng_compiler.profiles import get_profile

_FOUNDATION_CITATIONS: tuple[str, ...] = (
    "Llamzon, T. A. (1969). Standard Filipino English. Ateneo de Manila University Press.",
    "Schachter, P., & Otanes, F. T. (1972). Tagalog Reference Grammar. University of California Press.",
    "Gonzalez, A. (1983). When does an error become a feature of Philippine English? SEAMEO RELC.",
    "Bautista, M. L. S. (2000). Defining Standard Philippine English: Its Status and Grammatical Features. De La Salle University Press.",
    "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
)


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

    def to_compact_rejuicer(self) -> dict[str, Any]:
        """Return a minimal (~120-token) positive voice anchor for failed check_pheng responses."""
        return {
            "profile": self.profile.value,
            "information_order": self.information_order,
            "exemplar_good": self.exemplar_good,
        }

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


REGISTER_BRIEFS: dict[ProfileName, RegisterBrief] = {
    ProfileName.GENERAL: RegisterBrief(
        profile=ProfileName.GENERAL,
        information_order=(
            "Frame (context, condition, or reason) -> Core Claim -> Supporting Detail. "
            "Anchor completed versus ongoing actions naturally, keep pure US-aligned PhEng, "
            "and state causes directly without rhetorical theater."
        ),
        voice_principles=(
            "Front conditional or causal context before presenting the main point (Schachter & Otanes, 1972).",
            "Distinguish completed ('has already'), ongoing ('is still'), and pending states naturally rather than chaining bare verbs (Bautista, 2004).",
            "Maintain educated monolingual English without Taglish particles or condescending tropes (Llamzon, 1969; Park et al., 2026).",
            "Avoid LLM contrast templates ('not X, but Y'), stock clichés, and stacked rule-of-three padding (Paech et al., 2026; Shaib et al., 2026).",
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
            "Because commuter volume across Metro Manila continues to exceed existing road capacity, "
            "even minor bottlenecks quickly stall adjacent corridors. Although rail lines and busways already carry "
            "millions of passengers daily, uneven feeder connections still push many riders toward private vehicles."
        ),
    ),
    ProfileName.FORMAL: RegisterBrief(
        profile=ProfileName.FORMAL,
        information_order=(
            "Context / Reference -> Institutional Action or Finding -> Courteous Next Step. "
            "Expand all contractions, keep Philippine statutory units (PHT, metric), and end multi-paragraph notices politely."
        ),
        voice_principles=(
            "Open with clear situational or memorandum framing before stating directives or requests (Bautista, 2000).",
            "Use full uncontracted forms ('cannot', 'do not') and established ICE-PHI collocations such as 'for your reference' or 'avail of' where fitting (Gonzalez, 1983; ICE-PHI, 2004).",
            "Pair any foreign timezones or measurements with Philippine Standard Time (PHT, UTC+8) and metric units (RA 10535; BP Blg. 8).",
            "Close multi-paragraph advisories with a brief, courteous offer of assistance.",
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
            "Because the quarterly audit window closes at 5:00 PM PHT (UTC+8) on Friday, the secretariat has already "
            "posted the revised clearance forms for your reference. Offices that have not yet submitted their endorsement "
            "sheets may still avail of the online counter until noon.\n\n"
            "Please let us know if your unit requires any further clarification regarding the updated schedule."
        ),
    ),
    ProfileName.TECHNICAL: RegisterBrief(
        profile=ProfileName.TECHNICAL,
        information_order=(
            "Precondition / Scope -> Exact Mechanism or Procedure -> Verification Outcome. "
            "State causes and steps directly without filler phrases or staged contrasts."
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
            "without altering code blocks or URLs. You may run `pheng check` against Markdown files to inspect "
            "every rule violation before integrating the JSON payload into CI."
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
            "Include Philippine Standard Time (PHT) or metric labels whenever notices cite time or distance (RA 10535; BP Blg. 8).",
            "Avoid patronizing cultural tropes, contractions-free stiffness where unnecessary, and Western marketing clichés.",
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
            "Contextual Grounding / Scope -> Calibrated Empirical Finding -> Methodological Implication. "
            "Balance commitment and caution, expand contractions, and honor documented Philippine thesis norms."
        ),
        voice_principles=(
            "Calibrate scholarly claims with measured hedges ('suggests', 'indicates', 'appears to') rather than absolute boosters (Mojica, 2005; Gamad et al., 2024).",
            "Maintain formal academic register without informal quantifiers ('a lot of', 'huge'), exclamation marks, or contractions (Gustilo et al., 2018/2019).",
            "Use the bare mandative subjunctive inside recommendation clauses ('recommended that the unit adopt') (ICE-PHI, 2004; Borlongan, 2022).",
            "Local Philippine thesis conventions such as 'wherein' and third-person 'the researcher' remain valid here when applied consistently (Borlongan, 2017).",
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
            "Because corpus evaluations reveal uneven calibration across student drafts, the researcher designed a "
            "rubric wherein raters scored hedging and transition clarity separately. The preliminary scores indicate "
            "that explicit discourse modeling improves analytical cohesion, and the panel recommended that the "
            "department adopt the revised checklist next semester."
        ),
    ),
    ProfileName.ACADEMIC_INTL: RegisterBrief(
        profile=ProfileName.ACADEMIC_INTL,
        information_order=(
            "Research Context -> Hedged Empirical Claim -> Generalizable Contribution. "
            "Write for international peer-reviewed copyediting standards without localized thesis markers."
        ),
        voice_principles=(
            "Deploy interactive transitions and calibrated hedges ('suggests', 'is consistent with') without dogmatic boosters (Mojica, 2005; Gamad et al., 2024).",
            "Replace localized Philippine thesis markers ('wherein', 'the researcher') with international copyediting equivalents ('in which'/'where', 'this study'/'we') (Borlongan, 2017; Borlongan, 2022).",
            "Enforce bare mandative subjunctive ('proposed that the framework require'), zero contractions, and zero informalities (ICE-PHI, 2004).",
            "Eliminate synthetic LLM contrast scaffolding, tricolon clusters, and rhetorical colon reveals (Shaib et al., 2026).",
        ),
        research_anchors=(
            "Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). The International Corpus of English - Philippines (ICE-PHI). De La Salle University.",
            "Borlongan, A. M. (Ed.). (2022). Philippine English: Development, Structure, and Sociology of English in the Philippines. Routledge.",
            "Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges in Research Articles. BRU ELT Journal.",
            "Park, Jeong, & Kim (EMNLP 2026). Empirical study on English editing and AI detector false positives against non-native academic writing.",
        ),
        exemplar_bad=(
            "The researcher built a model wherein baseline hype is defeated head-on: "
            "it 100% proves that every metric improves!"
        ),
        exemplar_good=(
            "Because uncalibrated certainty claims frequently trigger editorial revision in peer-reviewed venues, "
            "this study has evaluated an interactive rubric in which reviewers scored metadiscourse balance across "
            "methods and discussion sections. Overall, the results indicate that structured hedging clarifies empirical "
            "scope. Accordingly, the authors recommend that future benchmark suites include multi-variety academic baselines."
        ),
    ),
}


def get_register_brief(profile: str | ProfileName = ProfileName.GENERAL) -> RegisterBrief:
    """Resolve a profile name or enum into its positive PhEng RegisterBrief."""
    cfg = get_profile(profile)
    return REGISTER_BRIEFS[cfg.name]


def register_brief_to_json(profile: str | ProfileName = ProfileName.GENERAL) -> str:
    """Return formatted JSON for a RegisterBrief."""
    return json.dumps(get_register_brief(profile).to_dict(), indent=2, ensure_ascii=False)
