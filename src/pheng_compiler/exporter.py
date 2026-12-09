"""Portable prompt and skill exporter generated directly from the live DepEd-PhEng registry."""

from __future__ import annotations

from pheng_compiler.blueprints import GENRE_BLUEPRINTS, PATTERN_BLUEPRINTS
from pheng_compiler.compiler import PhengCompiler
from pheng_compiler.models import DepEdPillar, DevelopmentPattern, ProfileName
from pheng_compiler.profiles import get_profile
from pheng_compiler.rejuicer import get_register_brief


def export_agent_prompt(
    *,
    target: str = "system",
    profile: str | ProfileName | None = None,
    compiler: PhengCompiler | None = None,
) -> str:
    """Export synchronized DepEd-Philippine English agent instructions from live metadata."""
    target_norm = target.strip().lower()
    if target_norm not in {"system", "agents-md", "skill", "cursor"}:
        raise ValueError(
            f"Unknown export target {target!r}. Expected one of: system, agents-md, skill, cursor."
        )

    comp = compiler or PhengCompiler()
    all_rules = comp.registry.all_rules()
    brief = get_register_brief(profile or ProfileName.GENERAL)
    cfg = get_profile(profile or ProfileName.GENERAL)

    lines: list[str] = []
    if target_norm == "skill":
        lines.extend(
            [
                "---",
                "name: deped-pheng-writer",
                "description: Write and revise prose for Filipino readers using the DepEd K-12/MATATAG/SHS English foundation, Joos speech styles, and pheng-compiler verification.",
                "---",
                "",
                "# DepEd–Philippine English Writing & Verification Protocol",
                "",
            ]
        )
    elif target_norm == "cursor":
        lines.extend(
            [
                "# Cursor Rules: DepEd–Philippine English Writing Standard",
                "",
            ]
        )
    elif target_norm == "agents-md":
        lines.extend(
            [
                "## Philippine English Writing Standard (DepEd–PhEng)",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "SYSTEM PROTOCOL: DEPED–PHILIPPINE ENGLISH HOLISTIC WRITING",
                "",
            ]
        )

    lines.extend(
        [
            (
                f"This writing protocol guides agents in Standard Philippine English across {len(all_rules)} active rules. "
                "Its curriculum scope spans DepEd K to 12 LAMC, MATATAG Grades 2 to 10, Senior High School subjects in "
                "Reading and Writing Skills, Oral Communication, Practical Research, and EAPP, together with CHED Purposive Communication. "
                f"In addition, the default setup pairs this guide with the `{cfg.name.value}` profile under the `{cfg.joos_style.value}` style for {cfg.matatag_text_type}."
            ),
            "",
            "### 1. Plan Before Writing (Upstream Blueprint)",
            "1. Select the matching **Register Profile** (`general`, `formal`, `technical`, `terse`, `academic`, `academic-intl`).",
            "2. Select the **DepEd Pattern of Development**: "
            + ", ".join(p.value for p in DevelopmentPattern)
            + ".",
            "3. For structured outputs, follow the matching **Genre Blueprint**: "
            + ", ".join(sorted(GENRE_BLUEPRINTS.keys()))
            + ".",
            "",
            "### 2. Embody the Four DepEd Properties of a Well-Written Text",
        ]
    )

    pillar_titles = {
        DepEdPillar.ORGANIZATION: "Organization",
        DepEdPillar.COHERENCE_COHESION: "Coherence and Cohesion",
        DepEdPillar.LANGUAGE_USE: "Language Use",
        DepEdPillar.MECHANICS: "Mechanics",
    }
    for pillar in DepEdPillar:
        p_rules = comp.registry.by_pillar(pillar)
        sample_goals = "; ".join(r.metadata.deped_goal for r in p_rules[:3])
        lines.append(f"- **{pillar_titles[pillar]} ({len(p_rules)} rules):** {sample_goals}")

    lines.extend(
        [
            "",
            "### 3. Non-Negotiable Filipino Reader Clarity Habits",
            "- Give every sentence one clear communicative job (`S-TV-DO` / `S-LV-C` clarity) without stuffing lists into parentheses or stacking hyphenated pre-modifiers.",
            "- Carry key nouns forward across adjacent sentences via explicit lexical reiteration (`defines six profiles. The six profiles are...`).",
            "- Use job-tagged transitions (`Additionally,`, `Furthermore,`, `However,`, `Consequently,`) deliberately; never repeat identical markers back-to-back, and leave new sub-topics bare.",
            "- Split causes and consequences into paced sentences rather than tacking trailing `-ing` or bare `so` payoff clauses onto sentence ends.",
            "- Stay monolingual Standard PhEng (no Taglish particles or patronizing greetings), honor local PhEng forms (`avail of`, `for your reference`, `in the meantime`), and avoid Western LLM clichés or phantom-foil contrasts.",
            "",
            "### 4. Deterministic Verification & Revision Loop",
            "- Run `check_pheng` (MCP) or `uv run pheng check --profile <profile> --strict` before finalizing substantive prose.",
            "- Treat `AI006` seriously: rewrite flagged rhetorical, bare-`so`, or compressed sentences structurally from scratch rather than swapping surface synonyms.",
            "",
            f"### 5. Reference Target ({brief.profile.value})",
            f"> {brief.exemplar_good}",
            "",
            "### 6. Cause-and-Effect & Definition Pattern Quick Anchors",
            f"- **Cause-Effect:** {PATTERN_BLUEPRINTS[DevelopmentPattern.CAUSE_EFFECT].exemplar}",
            f"- **Definition:** {PATTERN_BLUEPRINTS[DevelopmentPattern.DEFINITION].exemplar}",
        ]
    )

    return "\n".join(lines).rstrip() + "\n"
