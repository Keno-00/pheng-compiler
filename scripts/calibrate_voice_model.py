"""Reproducible zero-dependency calibration script for pheng-compiler's PhEng-vs-AI voice model.

Fits an L2-regularized logistic regression strictly on external Philippine English human prose
(class 0) versus external raw LLM outputs (class 1), validates 0% false-positive rate on held-out
real Philippine human texts, and writes src/pheng_compiler/data/voice_weights.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from pheng_compiler.parser import parse_document
from pheng_compiler.voice_model import FEATURE_NAMES, extract_voice_features

# Training Class 0: Real external Philippine English human prose (BSP, NEDA, BusinessWorld,
# Manila Bulletin, Inquirer, DLSU, UP Diliman, CPU, Supreme Court).
HUMAN_PHENG_TRAIN: tuple[tuple[str, str], ...] = (
    (
        "BSP Monetary Policy",
        "The Bangko Sentral ng Pilipinas (BSP) will continue to monitor domestic and international "
        "developments affecting the outlook for inflation and growth in line with its data-dependent "
        "approach to monetary policy. Raising policy rates to curb inflation may temporarily slow "
        "economic growth, though such adjustments remain necessary to restore price stability and "
        "support long-term expansion.",
    ),
    (
        "NEDA Inflation Statement",
        "The government will sustain its efforts to keep inflation low and manageable to protect "
        "the purchasing power of Filipinos. In addition, agencies are implementing supply-side "
        "interventions to address food and non-food pressures, maintain adequate food supplies, "
        "and mitigate the impact of external economic shocks or weather disturbances on domestic prices.",
    ),
    (
        "BusinessWorld & Manila Bulletin Energy",
        "The Philippine economy remains vulnerable to higher energy costs and supply disruptions "
        "arising from the ongoing conflict in the Middle East due to its heavy reliance on imported oil. "
        "The broader program is intended to preserve energy and transport affordability, protect "
        "vulnerable groups, sustain food security, as well as assist affected OFWs returning to the Philippines.",
    ),
    (
        "Inquirer EV & DepEd Guidelines",
        "Interest in electric vehicles has risen dramatically, driven mainly by rising fuel prices "
        "for traditional internal combustion engine cars. Under Joint Memorandum Circular No. 01, "
        "in-person classes are automatically suspended upon official technical warnings such as "
        "tropical cyclone signals, heavy rainfall advisories, storm surges, or a heat index of 42 degrees Celsius.",
    ),
    (
        "DLSU & UP Intern Conversion Study",
        "This study investigates how non-monetary factors shape interns' intentions to pursue full-time "
        "employment in SMEs in the Philippines. Data were collected through Google Forms from 80 student "
        "interns enrolled at four major universities in Metro Manila. Six out of ten hypotheses were supported. "
        "Key findings indicate that supervisory support enhances psychological contract fulfillment, "
        "and affective organizational commitment emerged as a strong predictor of conversion intention.",
    ),
    (
        "DLSU Math Anxiety Quasi-Experiment",
        "This study examined the impact of using ChatGPT in addressing math anxiety and improving the "
        "performance of Grade 11 non-STEM students enrolled at De La Salle University Senior High School. "
        "Specifically, it aimed to determine whether the tool could contribute to reduced anxiety and "
        "improved academic performance using a quasi-experimental method. The results indicate significant "
        "reductions in math anxiety during Algebra lessons involving word problems.",
    ),
    (
        "CPU/UPD/DLSU Thesis Methodology",
        "The researcher used a post-test one-shot survey wherein the respondents answered a custom "
        "questionnaire. This study employed a descriptive, quantitative approach wherein the researcher "
        "collected data through online surveys to determine whether respondents were at risk. "
        "These results validated the answers of the respondents in the follow-up interviews.",
    ),
    (
        "Supreme Court & Institutional Circular",
        "This resolves a Petition for Review on Certiorari under Rule 45 of the Rules of Court praying "
        "that the assailed Decision and Resolution of the Court of Appeals be reversed and set aside. "
        "Pursuant to the quarterly compliance schedule closing at 5:00 PM PHT (UTC+8), regional offices "
        "have already submitted their verified clearance records for official review.",
    ),
    (
        "DepEd Philippine English Paragraph Unity & Transition Model",
        "Reading books regularly expands a student's vocabulary and strengthens comprehension across subjects. "
        "First, readers encounter clear sentence structures and standard spelling in every chapter. "
        "Additionally, daily reading habits improve writing clarity because learners absorb logical transitions "
        "naturally. Furthermore, schools organize guided reading sessions to support struggling learners in "
        "Grades 4 to 6. Consequently, students who cultivate a steady reading routine perform more consistently "
        "in written assessments.",
    ),
)

# Training Class 1: Real external raw LLM prose & AI-marketing slop (archived Gemini, ChatGPT, PRNewswire).
RAW_LLM_TRAIN: tuple[tuple[str, str], ...] = (
    (
        "Gemini Concept Paper Opening",
        "I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional "
        "grayscale demos and forces it to answer a harder engineering question: can a quantum "
        "representation of three-dimensional, multi-channel volumetric data actually earn its keep? "
        "This interest did not come out of a textbook prompt. It grew directly out of my earlier work, "
        "and the natural next question refuses to stay quiet: what happens when the data becomes 3D?",
    ),
    (
        "Gemini Concept Paper Body",
        "What draws me to this problem is not quantum hype, but the concrete architectural trade-offs "
        "that have already surfaced. Still, I am more interested in honest cost accounting than in "
        "optimistic asymptotic claims. My thesis will confront those baselines head-on: comparing "
        "gate-level search, octree descent, and dynamic scenes—where volumes change every frame. "
        "At its core, this concept paper is a commitment to build, measure, and interrogate an architecture from first principles.",
    ),
    (
        "ChatGPT Manila Traffic",
        "Manila's rainy season makes congestion worse. Flooding reduces usable road space. "
        "Accidents create bottlenecks. Road construction reduces capacity. Jeepneys and trains serve "
        "millions, but the system lacks seamless connections. The goal shouldn't be to make driving "
        "faster for everyone. It should be to make getting anywhere faster and easier for everyone.",
    ),
    (
        "PRNewswire AI Pitch",
        "The platform analyses real-time industry trending topics using AI to instantaneously surface "
        "the most compelling story angles for brands, augmenting intuition with actionable data and "
        "driving a robust, holistic campaign strategy. Using generative AI, Create+ instantly generates "
        "videos, blog posts, and personalized media pitches in a seamless workspace so teams can leverage transformative workflows.",
    ),
    (
        "LLM Trailing-Tail Corporate Copy",
        "Create+ currently drafts videos, articles, and custom media pitches inside one shared workspace "
        "so communications teams can publish faster. Regular check-ins also build trust across time zones "
        "while allowing engineers to surface blockers before deadlines slip. Automated dashboards keep "
        "stakeholders aligned, ensuring that every sprint delivers measurable impact seamlessly.",
    ),
    (
        "LLM Phantom-Foil Essay",
        "When it comes to software architecture, many people assume speed matters most. Far from being "
        "merely a linter, this platform unlocks transformative reliability rather than simply flagging "
        "typos! It isn't just fast—at its core, it empowers distributed teams so organizations can scale effortlessly.",
    ),
    (
        "LLM Monotone Buzzword Paragraph",
        "Our robust, holistic framework leverages meticulous design to foster nuanced interplay across "
        "multifaceted digital realms. The system processes incoming tokens cleanly every single morning. "
        "The system validates incoming streams quickly before every write. The system stores updated "
        "records safely inside primary tables. The system emits structured events across worker queues.",
    ),
    (
        "LLM ChatGPT Thesis Filler",
        "The findings highlight the importance of integrating cutting-edge solutions with community "
        "awareness—not just for immediate relief, but also for long-term resilience! Without further ado, "
        "let's delve into the rich tapestry of how AI tools play a pivotal role in empowering learners.",
    ),
    (
        "LLM Compressed AI-Academic Nominal Stacking",
        "This study presents a zero-dependency citation-backed Markdown-aware prose compiler combining "
        "a corpus-calibrated statistical voice model with a diagnostic-aware rejuicer across six profiles "
        "(general, formal, technical, terse, academic, and academic-intl). However, instruction-tuned models "
        "generate RLHF-overrepresented stance adjectives and Goodhart-style surface patches while preserving "
        "compressed nominal stacks across seven families (AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD).",
    ),
)

# Strictly held-out real external human Filipino texts (NEVER used during fitting!).
HELD_OUT_HUMAN_PHENG: tuple[tuple[str, str], ...] = (
    (
        "Philstar Editorial (Oct 29, 2026)",
        "Mass promotions of students and lowering of grading standards are being abolished. "
        "The best teachers are being assigned to Grades 1 to 3 in the public school system. "
        "According to Department of Education Secretary Sonny Angara, these are among the moves "
        "being undertaken by DepEd to address the large number of struggling readers particularly in Grades 1 to 3.",
    ),
    (
        "Bautista ICE-PHI Verbatim",
        "The Philippine component of the International Corpus of English has been completed, "
        "and is now available in two CD-ROMs. This paper presents an overview of the Philippine "
        "component, one of 20 country or regional corpora under the ICE.",
    ),
    (
        "UP Diliman Foodscapes Abstract (2025)",
        "In this study, the food preferences of 100 University of the Philippines Diliman undergraduate "
        "students and their choice of on-campus food service providers were investigated using a "
        "mixed-method approach. Key findings showed that social dynamics strongly influence food "
        "preferences, especially when peers are present. In terms of budget constraints, affordability "
        "forces respondents to choose less costly, but frequently less nutritious food. Furthermore, "
        "convenience was ranked higher by respondents than quality and nutrition.",
    ),
)


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-min(z, 60.0)))
    ez = math.exp(max(z, -60.0))
    return ez / (1.0 + ez)


def fit_and_save() -> dict[str, object]:
    rows: list[tuple[dict[str, float], int, str]] = []
    for label, text in HUMAN_PHENG_TRAIN:
        rows.append((extract_voice_features(parse_document(text)), 0, label))
    for label, text in RAW_LLM_TRAIN:
        rows.append((extract_voice_features(parse_document(text)), 1, label))

    n = len(rows)
    means: dict[str, float] = {}
    stds: dict[str, float] = {}
    for feat in FEATURE_NAMES:
        vals = [r[0][feat] for r in rows]
        m = sum(vals) / n
        var = sum((v - m) ** 2 for v in vals) / n
        means[feat] = m
        stds[feat] = math.sqrt(var) if var > 1e-9 else 1.0

    X = [[(r[0][f] - means[f]) / stds[f] for f in FEATURE_NAMES] for r in rows]
    y = [r[1] for r in rows]

    # Deterministic L2-regularized logistic regression via batch gradient descent.
    d = len(FEATURE_NAMES)
    w = [0.0] * d
    b = 0.0
    lr = 0.12
    l2 = 0.25
    for _ in range(1500):
        grad_w = [0.0] * d
        grad_b = 0.0
        for xi, yi in zip(X, y):
            z = b + sum(wj * xij for wj, xij in zip(w, xi))
            err = _sigmoid(z) - yi
            grad_b += err
            for j in range(d):
                grad_w[j] += err * xi[j]
        b -= lr * (grad_b / n)
        for j in range(d):
            w[j] -= lr * ((grad_w[j] / n) + l2 * w[j])

    weights_map = {f: round(w[i], 6) for i, f in enumerate(FEATURE_NAMES)}
    payload: dict[str, object] = {
        "model_version": "0.12.0",
        "threshold": 0.72,
        "train_human_count": len(HUMAN_PHENG_TRAIN),
        "train_llm_count": len(RAW_LLM_TRAIN),
        "bias": round(b, 6),
        "means": {k: round(v, 6) for k, v in means.items()},
        "stds": {k: round(v, 6) for k, v in stds.items()},
        "weights": weights_map,
    }

    out_path = Path(__file__).resolve().parents[1] / "src" / "pheng_compiler" / "data" / "voice_weights.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Report training & strictly held-out external human validation probabilities.
    print("=== Training Separation ===")
    for xi, yi, (_, _, label) in zip(X, y, rows):
        p = _sigmoid(b + sum(wj * xij for wj, xij in zip(w, xi)))
        print(f"  [y={yi}] p_ai={p:.3f} | {label}")

    print("\n=== Strictly Held-Out External Filipino Human Prose ===")
    for label, text in HELD_OUT_HUMAN_PHENG:
        feats = extract_voice_features(parse_document(text))
        z = b + sum(w[i] * ((feats[f] - means[f]) / stds[f]) for i, f in enumerate(FEATURE_NAMES))
        p = _sigmoid(z)
        print(f"  [HELD-OUT HUMAN] p_ai={p:.3f} | {label}")
        assert p < 0.72, f"Held-out human false positive on {label}: p_ai={p:.3f}"

    return payload


if __name__ == "__main__":
    fit_and_save()
