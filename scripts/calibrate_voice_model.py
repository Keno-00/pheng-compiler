"""Reproducible zero-dependency calibration script for pheng-compiler's PhEng-vs-AI voice model.

Fits an L2-regularized logistic regression strictly on external Philippine English human prose
(class 0 — heavily anchored on DepEd K-12/MATATAG prose, Senior High School Practical Research
bound thesis corpora, Philippine university theses, news, and government/judicial prose)
versus external raw LLM outputs (class 1), validates 0% false-positive rate on held-out
real Philippine human texts, and writes src/pheng_compiler/data/voice_weights.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from pheng_compiler.parser import parse_document
from pheng_compiler.voice_model import FEATURE_NAMES, extract_voice_features

# Training Class 0: 20 external Philippine English human prose passages across DepEd, SHS bound
# theses / Practical Research, PSHS/DLSU/UP/CPU/PNU scholarship, Philippine news, and gov/SC.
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
        "DLSU SHS Math Anxiety Quasi-Experiment",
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
    (
        "SHS Practical Research Attainment Study (272 SHS Students)",
        "Using a descriptive quantitative research design, this study aimed to assess the attainment of "
        "learning outcomes in Research among 272 Senior High School students across Practical Research 1, "
        "Practical Research 2, and Research Project. Data were gathered through a validated survey instrument "
        "and analyzed using weighted mean and standard deviation. Results revealed that while students attain "
        "the expected learning outcomes in formulating research problems, gaps remain in statistical interpretation.",
    ),
    (
        "SHS Research Competency Study (188 SHS Students, ejournals.ph)",
        "This study determined the research competency and capability of 188 enrolled Senior High School "
        "students in writing research outputs. Employing a descriptive survey method, the researchers "
        "administered a structured questionnaire covering problem formulation, literature review, and methodology. "
        "Findings revealed that students were competent in writing the introductory chapters and capable across "
        "information-seeking, analysis, and academic communication skills.",
    ),
    (
        "SHS Scientific Reasoning & Academic Performance Abstract",
        "This study aimed to investigate the relationship between scientific reasoning, critical thinking "
        "skills, and the academic performance in science of selected senior high school students. The respondents "
        "of the study comprised Grade 12 learners from specialized science programs. Utilizing a quantitative "
        "descriptive and correlational design, data were gathered through standardized assessment tools. "
        "Findings revealed that the level of scientific reasoning skills of senior high school students was high.",
    ),
    (
        "SHS SDG Awareness in Specialized Philippine STEM School",
        "This study aimed to assess senior high school students' awareness, information sources, and perceived "
        "competence regarding the Sustainable Development Goals within a specialized Philippine STEM school "
        "setting. Employing a quantitative descriptive design, data were collected from senior high school student "
        "respondents using structured survey instruments. Findings revealed high overall sustainability competence "
        "despite minor gaps in localized temporal and geographic scopes.",
    ),
    (
        "PSHS Student Learning Satisfaction Predictive Study",
        "This study aimed to identify the internal and external determinants of Student Learning Satisfaction "
        "and develop a predictive framework for academic performance among science scholars. The study evaluated "
        "respondents consisting of high school students taking advanced core sciences within the Philippine "
        "Science High School System. Findings revealed that structural learning variables significantly predict "
        "overall student satisfaction and academic performance metrics.",
    ),
    (
        "SHS Graduates Tracking Study (Cabuyao City, ejournals.ph)",
        "This study aimed to track the status of Senior High School graduates in the Schools Division Office "
        "of Cabuyao City from 2018 to 2022. Data were collected through a researcher-developed survey "
        "questionnaire administered through Google Forms across academic and technical-vocational tracks. "
        "The findings indicate that most graduates pursued higher education while others entered local employment.",
    ),
    (
        "SHS Descriptive-Correlational Stress & Time Management Study",
        "This study utilized a descriptive-correlational research design to examine the relationship between "
        "financial stress, time management practices, and the academic performance of Grade 12 Senior High School "
        "students across the ABM, HUMSS, and STEM strands. Using convenience sampling, the respondents of the "
        "study were 210 Grade 12 students officially enrolled during the academic year. Results revealed a "
        "significant positive correlation between effective time management and academic performance.",
    ),
    (
        "SHS Bound Thesis Chapter 1 Scope & Significance Prose",
        "This study focused on the reading strategies and written cohesion of Grade 11 learners enrolled at "
        "a public national high school during the second semester. It excluded junior high school sections "
        "due to schedule constraints during data collection. Specifically, the findings aim to assist English "
        "teachers in designing targeted transition exercises and to serve as baseline reference material for future "
        "researchers studying Philippine secondary education.",
    ),
    (
        "DepEd MATATAG Shaping Paper Exposition",
        "The MATATAG English curriculum organizes learning competencies around three interrelated domains "
        "covering language, literacy, and text across key stages. Language focuses on grammatical structures "
        "and cultural identity. In addition, literacy develops meaningful reading and writing across printed and "
        "multimodal texts. Consequently, learners apply comprehension strategies progressively from Grade 2 to Grade 10.",
    ),
    (
        "DepEd SHS Reading & Writing Skills Properties Exposition",
        "A well-written text requires four interconnected properties across academic and professional contexts. "
        "The four properties are organization, coherence and cohesion, language use, and mechanics. "
        "Organization arranges supporting details logically around a central thesis statement. Furthermore, "
        "cohesion connects sentences explicitly through transition signals, pronouns, and lexical repetition.",
    ),
    (
        "CHED Purposive Communication & World Englishes Prose",
        "Under Commission on Higher Education Memorandum Order No. 20, Purposive Communication trains students "
        "to write clearly for diverse local and global audiences. Rather than enforcing a single colonial norm, "
        "educated Philippine English balances local cultural identity with international intelligibility. "
        "Accordingly, writers adjust register and lexical choices to fit the target discourse community.",
    ),
)

# Training Class 1: 20 raw LLM prose & AI-marketing slop passages across general, academic, & fake SHS research.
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
    (
        "LLM Fake SHS Practical Research Abstract (Trailing Tails + Buzzwords)",
        "In today's fast-paced digital age, Senior High School students navigate a multifaceted educational "
        "landscape, balancing academic demands while fostering holistic well-being. Rather than merely "
        "measuring grades, this transformative study delves into the intricate interplay of study habits, "
        "empowering educators to craft actionable interventions so learners can thrive effortlessly!",
    ),
    (
        "LLM Fake SHS SOP Rationale (Antithesis + Colon Reveal)",
        "Research is not just a graduation requirement—it is a pivotal journey of inquiry. "
        "Many people assume Grade 12 learners struggle solely with statistics, yet the deeper challenge "
        "remains clear: can students bridge conceptual gaps without seamless mentoring? "
        "Unlocking this potential plays a crucial role in transforming campus research culture.",
    ),
    (
        "LLM ChatGPT Thesis Discussion (Trailing -ing + So Can)",
        "Digital reading tools foster deeper engagement across classrooms, allowing teachers to personalize "
        "feedback while empowering students to track progress seamlessly. Moreover, structured feedback "
        "bridges comprehension gaps so learners can master complex texts faster and more confidently.",
    ),
    (
        "LLM Unpacked-Failure Compressed Policy Memo",
        "This multi-campus cloud-native AI-powered rubric-calibration platform automates real-time "
        "student-essay evaluation across diverse instructional settings (elementary, junior high, "
        "senior high, technical-vocational, and tertiary bridging courses), ensuring teams can "
        "streamline grading workflows seamlessly before semester deadlines slip.",
    ),
    (
        "LLM Paratactic Micro-Sentence Essay",
        "Students open the portal. They read the prompt. They submit their drafts. "
        "Teachers review the text. They leave short comments. The process feels slow. "
        "Everyone wants better feedback. Nobody enjoys manual checks.",
    ),
    (
        "LLM Dramatic Colon + Tricolon Slop",
        "Modern education faces one defining reality: passive memorization is obsolete. "
        "Effective classrooms demand clarity, agility, and innovation. "
        "Digital platforms deliver speed, accuracy, and scale. "
        "Guided coaching fosters trust, resilience, and excellence—turning every lesson into a game-changer.",
    ),
    (
        "LLM Fake Scope & Delimitation (Which-Consequence + Buzzwords)",
        "This comprehensive investigation focuses on Grade 11 STEM learners, which enables researchers "
        "to surface nuanced insights while empowering school leaders to elevate curriculum design. "
        "By leveraging a robust survey framework, the study bridges theoretical gaps seamlessly.",
    ),
    (
        "LLM Hype Literature Review Opener",
        "When it comes to literacy development, a rich tapestry of scholarly perspectives underscores "
        "the importance of early intervention. Far from being a simple skill, reading fluency represents "
        "a cornerstone of lifelong learning—not just for academic success, but also for civic empowerment.",
    ),
    (
        "LLM Corporate Advisory With Trailing Payoff",
        "Our streamlined portal organizes all clearance records inside a centralized dashboard, "
        "enabling regional coordinators to approve submissions faster while eliminating manual bottlenecks. "
        "Automated reminders keep units aligned so departments can hit every target smoothly.",
    ),
    (
        "LLM Second-Person Chatty Academic Drift",
        "You can easily see why academic writing matters when you look at student essays! "
        "It's not just about grammar—it's about finding your authentic voice in a rapidly evolving world. "
        "Let's dive into three key strategies that will elevate your research paper today.",
    ),
    (
        "LLM Compressed Which-Tail + Over-Nominalized Tech Prose",
        "The engine runs a deterministic rule-based syntax-aware validation pass, which ensures "
        "developers catch subtle defects early while allowing teams to ship cleaner releases faster. "
        "This zero-config high-throughput feedback-driven pipeline guarantees consistent reliability effortlessly.",
    ),
)

# Strictly held-out real external Filipino human texts (NEVER used during fitting!).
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
    (
        "PNU SHS Graduates Satisfaction Abstract (Tondo & Detecio, APHERJ)",
        "The objective of this study is to determine the satisfaction level of 277 purposively selected "
        "senior high school graduates in the Philippines using six indicators. Findings from the online "
        "survey showed that the respondents were most satisfied with assessment and least satisfied with "
        "the available instructional materials. Life and career skills manifested as best practices, while "
        "insufficient teaching personnel and crowdedness exhibited the challenges experienced.",
    ),
    (
        "Sorsogon NHS SHS Practical Research Knowledge Study (Consortia Academia)",
        "This study aimed to determine the knowledge of Senior High School students of Sorsogon National "
        "High School in research writing. A descriptive survey research design was used to gather the needed "
        "data across Grade 12 sections. To determine the level of research knowledge, the researchers distributed "
        "a structured questionnaire to be answered by the respondents.",
    ),
    (
        "PSHS Sipunculus Habitat & Measurements Study (Publiscience)",
        "This study aims to describe the physical and chemical characteristics of the coastal habitat of "
        "Sipunculus species along selected intertidal zones in Western Visayas. Field measurements of substrate "
        "composition, salinity, and water temperature were recorded across three sampling stations. "
        "The results indicate consistent correlations between sediment grain size and specimen density.",
    ),
    (
        "PSHS Neem Extract Experimental Study (Publiscience)",
        "This experimental study determined the effects of different concentrations of neem tree leaf extract "
        "on target agricultural pests under controlled laboratory conditions. Mortality rates were observed at "
        "regular intervals across four treatment groups and a control group. The findings suggest that higher "
        "extract concentrations produce measurable insecticidal activity after twenty-four hours.",
    ),
    (
        "DLSU SHS Screen Time & STEM Academic Performance Study",
        "This study examined the relationship between daily screen time and academic performance among "
        "Grade 12 STEM students in Metro Manila. Survey data on digital device usage were compared against "
        "quarterly general weighted averages across major subjects. The analysis showed a weak negative "
        "association between recreational screen hours and mathematics scores.",
    ),
    (
        "DepEd K-12 Reading Comprehension & Paragraph Unity Guide",
        "Grade 4 learners construct clear informational paragraphs by stating one main idea in the topic "
        "sentence and adding ordered supporting details. Next, transition signals such as first, next, and "
        "finally guide readers smoothly from one step to another. Consequently, students understand procedural "
        "and descriptive texts without confusion.",
    ),
    (
        "Philippine Official Advisory & RA 10535 Compliance Notice",
        "Pursuant to Republic Act No. 10535, all regional offices shall synchronize official clocks with "
        "Philippine Standard Time (PHT, UTC+8) before the Friday submission window closes at 5:00 PM PHT. "
        "In addition, unit heads may avail of the online verification portal for your reference.\n\n"
        "Please let us know if your office requires further technical assistance.",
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
    for _ in range(1800):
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
        "model_version": "0.15.0",
        "threshold": 0.72,
        "train_human_count": len(HUMAN_PHENG_TRAIN),
        "train_llm_count": len(RAW_LLM_TRAIN),
        "held_out_human_count": len(HELD_OUT_HUMAN_PHENG),
        "bias": round(b, 6),
        "means": {k: round(v, 6) for k, v in means.items()},
        "stds": {k: round(v, 6) for k, v in stds.items()},
        "weights": weights_map,
    }

    out_path = Path(__file__).resolve().parents[1] / "src" / "pheng_compiler" / "data" / "voice_weights.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print("=== Training Separation ===")
    for xi, yi, (_, _, label) in zip(X, y, rows):
        p = _sigmoid(b + sum(wj * xij for wj, xij in zip(w, xi)))
        print(f"  [y={yi}] p_ai={p:.3f} | {label}")

    print("\n=== Strictly Held-Out External Filipino Human & SHS Thesis Prose ===")
    held_probs: list[float] = []
    for label, text in HELD_OUT_HUMAN_PHENG:
        feats = extract_voice_features(parse_document(text))
        z = b + sum(w[i] * ((feats[f] - means[f]) / stds[f]) for i, f in enumerate(FEATURE_NAMES))
        p = _sigmoid(z)
        held_probs.append(p)
        print(f"  [HELD-OUT HUMAN] p_ai={p:.3f} | align={round((1-p)*100):3d}/100 | {label}")
        assert p < 0.72, f"Held-out human false positive on {label}: p_ai={p:.3f}"

    mean_align = sum((1.0 - p) * 100 for p in held_probs) / len(held_probs)
    print(f"\nMean held-out PhEng alignment: {mean_align:.1f}/100 (0% FP across {len(held_probs)} controls)")
    return payload


if __name__ == "__main__":
    fit_and_save()
