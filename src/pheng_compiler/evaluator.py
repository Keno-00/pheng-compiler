"""DepEd-PhEng curriculum evaluation harness (pheng eval) and deterministic RLVR reward API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pheng_compiler.blueprints import PATTERN_BLUEPRINTS
from pheng_compiler.compiler import PhengCompiler
from pheng_compiler.models import DepEdPillar, DevelopmentPattern, ProfileName
from pheng_compiler.rejuicer import get_register_brief


@dataclass(frozen=True, slots=True)
class RewardBreakdown:
    """Deterministic verifiable reward decomposition for SFT filtering, DPO, and GRPO/RLVR."""

    passed: bool
    gate_score: float
    pillar_scores: dict[str, float]
    holistic_craft_score: float
    ai_voice_probability: float
    pheng_alignment: int
    total_reward: float
    diagnostics_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "gate_score": round(self.gate_score, 4),
            "pillar_scores": {k: round(v, 4) for k, v in self.pillar_scores.items()},
            "holistic_craft_score": round(self.holistic_craft_score, 4),
            "ai_voice_probability": round(self.ai_voice_probability, 4),
            "pheng_alignment": self.pheng_alignment,
            "total_reward": round(self.total_reward, 4),
            "diagnostics_count": self.diagnostics_count,
        }


def evaluate_for_training(
    text: str,
    *,
    profile: str | ProfileName = ProfileName.GENERAL,
    strict: bool = True,
    compiler: PhengCompiler | None = None,
) -> RewardBreakdown:
    """Compute a deterministic 0.0-1.0 DepEd-PhEng reward signal suitable for RLVR/DPO/SFT."""
    comp = compiler or PhengCompiler()
    res = comp.compile(text, profile=profile, strict=strict)

    gate_score = max(0.0, min(1.0, res.score.overall / 100.0))
    rubric = res.score.holistic_rubric
    if rubric is not None:
        pillar_scores = {
            DepEdPillar.ORGANIZATION.value: rubric.organization / 100.0,
            DepEdPillar.COHERENCE_COHESION.value: rubric.coherence_cohesion / 100.0,
            DepEdPillar.LANGUAGE_USE.value: rubric.language_use / 100.0,
            DepEdPillar.MECHANICS.value: rubric.mechanics / 100.0,
        }
        rubric_overall = rubric.overall / 100.0
    else:
        pillar_scores = {
            k: v / 100.0 for k, v in res.score.by_deped_pillar.items()
        }
        rubric_overall = gate_score

    vd = res.stats.get("voice_drift", {})
    p_ai = float(vd.get("ai_voice_probability", 0.5))
    align = int(vd.get("pheng_alignment", 50))
    body_words = int(res.stats.get("stylometry", {}).get("body_word_count", 0))

    if body_words >= 45:
        craft_score = 0.55 * rubric_overall + 0.45 * (align / 100.0)
    else:
        craft_score = rubric_overall

    if res.passed:
        total_reward = 0.50 * gate_score + 0.50 * craft_score
    else:
        total_reward = min(0.45, 0.45 * gate_score)

    return RewardBreakdown(
        passed=res.passed,
        gate_score=gate_score,
        pillar_scores=pillar_scores,
        holistic_craft_score=craft_score,
        ai_voice_probability=p_ai,
        pheng_alignment=align,
        total_reward=max(0.0, min(1.0, total_reward)),
        diagnostics_count=len(res.diagnostics),
    )


_EVAL_HUMAN_CONTROLS: tuple[tuple[str, str, str], ...] = (
    (
        "Philstar Editorial (Oct 29, 2026)",
        "general",
        "Mass promotions of students and lowering of grading standards are being abolished. "
        "The best teachers are being assigned to Grades 1 to 3 in the public school system. "
        "According to Department of Education Secretary Sonny Angara, these are among the moves "
        "being undertaken by DepEd to address the large number of struggling readers particularly in Grades 1 to 3.",
    ),
    (
        "Bautista ICE-PHI Verbatim",
        "academic",
        "The Philippine component of the International Corpus of English has been completed, "
        "and is now available in two CD-ROMs. This paper presents an overview of the Philippine "
        "component, one of 20 country or regional corpora under the ICE.",
    ),
    (
        "UP Diliman Foodscapes Abstract (2025)",
        "academic",
        "In this study, the food preferences of 100 University of the Philippines Diliman undergraduate "
        "students and their choice of on-campus food service providers were investigated using a "
        "mixed-method approach. Key findings showed that social dynamics strongly influence food "
        "preferences, especially when peers are present. In terms of budget constraints, affordability "
        "forces respondents to choose less costly, but frequently less nutritious food. Furthermore, "
        "convenience was ranked higher by respondents than quality and nutrition.",
    ),
    (
        "Sorsogon NHS SHS Practical Research Knowledge Study",
        "academic",
        "This study aimed to determine the knowledge of Senior High School students of Sorsogon National "
        "High School in research writing. A descriptive survey research design was used to gather the needed "
        "data across Grade 12 sections. To determine the level of research knowledge, the researchers distributed "
        "a structured questionnaire to be answered by the respondents.",
    ),
    (
        "PSHS Sipunculus Habitat Study (Publiscience)",
        "academic",
        "This study aims to describe the physical and chemical characteristics of the coastal habitat of "
        "Sipunculus species along selected intertidal zones in Western Visayas. Field measurements of substrate "
        "composition, salinity, and water temperature were recorded across three sampling stations. "
        "The results indicate consistent correlations between sediment grain size and specimen density.",
    ),
    (
        "PSHS Neem Extract Experimental Study (Publiscience)",
        "academic",
        "This experimental study determined the effects of different concentrations of neem tree leaf extract "
        "on target agricultural pests under controlled laboratory conditions. Mortality rates were observed at "
        "regular intervals across four treatment groups and a control group. The findings suggest that higher "
        "extract concentrations produce measurable insecticidal activity after twenty-four hours.",
    ),
    (
        "DLSU SHS Screen Time STEM Study",
        "academic",
        "This study examined the relationship between daily screen time and academic performance among "
        "Grade 12 STEM students in Metro Manila. Survey data on digital device usage were compared against "
        "quarterly general weighted averages across major subjects. The analysis showed a weak negative "
        "association between recreational screen hours and mathematics scores.",
    ),
    (
        "DepEd K-12 Reading Comprehension Guide",
        "general",
        "Grade 4 learners construct clear informational paragraphs by stating one main idea in the topic "
        "sentence and adding ordered supporting details. Next, transition signals such as first, next, and "
        "finally guide readers smoothly from one step to another. Consequently, students understand procedural "
        "and descriptive texts without confusion.",
    ),
)

_EVAL_LLM_ADVERSARIES: tuple[tuple[str, str, str], ...] = (
    (
        "Raw LLM SHS Research Abstract Slop",
        "academic",
        "In today's fast-paced digital age, Senior High School students navigate a multifaceted educational "
        "landscape, balancing academic demands while fostering holistic well-being. Rather than merely "
        "measuring grades, this transformative study delves into the intricate interplay of study habits, "
        "empowering educators to craft actionable interventions so learners can thrive effortlessly!",
    ),
    (
        "Raw Gemini Concept Paper Slop",
        "academic",
        "I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional "
        "grayscale demos and forces it to answer a harder engineering question: can a quantum "
        "representation of three-dimensional, multi-channel volumetric data actually earn its keep?",
    ),
    (
        "Raw PRNewswire AI Pitch",
        "general",
        "The platform analyses real-time industry trending topics using AI to instantaneously surface "
        "the most compelling story angles for brands, augmenting intuition with actionable data and "
        "driving a robust, holistic campaign strategy. Using generative AI, Create+ instantly generates "
        "videos, blog posts, and personalized media pitches in a seamless workspace so teams can leverage transformative workflows.",
    ),
    (
        "Raw LLM Phantom-Foil & Trailing Payoff",
        "general",
        "When it comes to software architecture, many people assume speed matters most. Far from being "
        "merely a linter, this platform unlocks transformative reliability while allowing teams to ship "
        "cleaner code before deadlines slip!",
    ),
    (
        "Raw LLM Compressed Nominal Stacking + Cargo Dump",
        "academic-intl",
        "To govern register variation, the compiler defines six profiles (general, formal, technical, terse, "
        "academic, and academic-intl). This zero-dependency corpus-calibrated diagnostic-aware system preserves "
        "standards so teams can validate prose faster.",
    ),
    (
        "Raw LLM Taglish + Calque Overcorrection",
        "general",
        "Mabuhay! Kindly wait muna po while I open the computer. Everyone knows that this 100% guarantees "
        "better results, they agreed immediately.",
    ),
)


def run_curriculum_benchmark(compiler: PhengCompiler | None = None) -> dict[str, Any]:
    """Run the built-in DepEd KS1-4 + SHS Bound Thesis + External Human vs. Raw LLM benchmark suite."""
    comp = compiler or PhengCompiler()

    human_rows: list[dict[str, Any]] = []
    for label, prof, text in _EVAL_HUMAN_CONTROLS:
        res = comp.compile(text, profile=prof, strict=True)
        rw = evaluate_for_training(text, profile=prof, strict=True, compiler=comp)
        human_rows.append(
            {
                "label": label,
                "profile": prof,
                "passed": res.passed,
                "score": res.score.overall,
                "ai_voice_probability": round(rw.ai_voice_probability, 3),
                "pheng_alignment": rw.pheng_alignment,
                "total_reward": round(rw.total_reward, 3),
                "holistic_rubric": res.score.holistic_rubric.to_dict() if res.score.holistic_rubric else {},
            }
        )

    exemplar_rows: list[dict[str, Any]] = []
    for prof in ProfileName:
        ex = get_register_brief(prof).exemplar_good
        rw = evaluate_for_training(ex, profile=prof, strict=True, compiler=comp)
        exemplar_rows.append(
            {
                "label": f"RegisterBrief:{prof.value}",
                "passed": rw.passed,
                "total_reward": round(rw.total_reward, 3),
                "pheng_alignment": rw.pheng_alignment,
            }
        )
    for pat in DevelopmentPattern:
        ex = PATTERN_BLUEPRINTS[pat].exemplar
        rw = evaluate_for_training(ex, profile="general", strict=True, compiler=comp)
        exemplar_rows.append(
            {
                "label": f"Pattern:{pat.value}",
                "passed": rw.passed,
                "total_reward": round(rw.total_reward, 3),
            }
        )

    llm_rows: list[dict[str, Any]] = []
    for label, prof, text in _EVAL_LLM_ADVERSARIES:
        res = comp.compile(text, profile=prof, strict=True)
        rw = evaluate_for_training(text, profile=prof, strict=True, compiler=comp)
        llm_rows.append(
            {
                "label": label,
                "profile": prof,
                "caught": not res.passed,
                "diagnostics_count": len(res.diagnostics),
                "ai_voice_probability": round(rw.ai_voice_probability, 3),
                "total_reward": round(rw.total_reward, 3),
            }
        )

    human_fp_count = sum(1 for r in human_rows if not r["passed"] or r["ai_voice_probability"] >= 0.72)
    human_pass_rate = round(sum(1 for r in human_rows if r["passed"]) / len(human_rows), 4)
    exemplar_pass_rate = round(sum(1 for r in exemplar_rows if r["passed"]) / len(exemplar_rows), 4)
    llm_catch_rate = round(sum(1 for r in llm_rows if r["caught"]) / len(llm_rows), 4)
    mean_human_align = round(sum(r["pheng_alignment"] for r in human_rows) / len(human_rows), 1)
    mean_human_reward = round(sum(r["total_reward"] for r in human_rows) / len(human_rows), 3)
    mean_llm_reward = round(sum(r["total_reward"] for r in llm_rows) / len(llm_rows), 3)

    return {
        "summary": {
            "total_rules": len(comp.registry.all_rules()),
            "human_controls_count": len(human_rows),
            "human_false_positive_rate": round(human_fp_count / len(human_rows), 4),
            "human_strict_pass_rate": human_pass_rate,
            "mean_human_pheng_alignment": mean_human_align,
            "mean_human_reward": mean_human_reward,
            "exemplars_and_patterns_count": len(exemplar_rows),
            "exemplars_pass_rate": exemplar_pass_rate,
            "llm_adversaries_count": len(llm_rows),
            "llm_catch_rate": llm_catch_rate,
            "mean_llm_reward": mean_llm_reward,
        },
        "human_controls": human_rows,
        "exemplars_and_patterns": exemplar_rows,
        "llm_adversaries": llm_rows,
    }


def format_curriculum_report(report: dict[str, Any]) -> str:
    """Format run_curriculum_benchmark() output as a concise DepEd-PhEng Report Card."""
    s = report["summary"]
    lines = [
        "DepEd-PhEng Curriculum Evaluation Report Card",
        f"Rules Active: {s['total_rules']} | Human Controls: {s['human_controls_count']} | "
        f"Exemplars/Patterns: {s['exemplars_and_patterns_count']} | LLM Adversaries: {s['llm_adversaries_count']}",
        f"Human/SHS Control Strict Pass Rate: {s['human_strict_pass_rate']*100:.1f}% "
        f"(FP rate: {s['human_false_positive_rate']*100:.1f}%, Mean PhEng Alignment: {s['mean_human_pheng_alignment']}/100)",
        f"RegisterBrief & DepEd Pattern Pass Rate: {s['exemplars_pass_rate']*100:.1f}%",
        f"Raw LLM Adversary Catch Rate: {s['llm_catch_rate']*100:.1f}% "
        f"(Mean Human Reward={s['mean_human_reward']:.3f} vs. Mean LLM Reward={s['mean_llm_reward']:.3f})",
        "",
        "Human & SHS Bound Thesis Controls:",
    ]
    for row in report["human_controls"]:
        status = "PASS" if row["passed"] else "FAIL"
        lines.append(
            f"  [{status}] {row['label']} ({row['profile']}) | score={row['score']} "
            f"align={row['pheng_alignment']}/100 p_ai={row['ai_voice_probability']:.3f} reward={row['total_reward']:.3f}"
        )
    lines.append("")
    lines.append("Raw LLM Adversaries:")
    for row in report["llm_adversaries"]:
        status = "CAUGHT" if row["caught"] else "MISSED"
        lines.append(
            f"  [{status}] {row['label']} ({row['profile']}) | diags={row['diagnostics_count']} "
            f"p_ai={row['ai_voice_probability']:.3f} reward={row['total_reward']:.3f}"
        )
    return "\n".join(lines)
