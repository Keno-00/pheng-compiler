# The DepEd–Philippine English Master Study & Architectural Blueprint

> **Purpose:** Establish Philippine English education—spanning the Department of Education (DepEd) **K to 12** and **MATATAG** English curricula (Grades 1–10), **Senior High School** core and applied English subjects (Grades 11–12), and **CHED *Purposive Communication***—as the primary cognitive, philosophical, empirical, and deterministic foundation of `pheng-compiler` and of all AI agent writing addressed to Filipino readers.
>
> **Status:** Master Architectural Specification & Curriculum Study (baseline codebase: `v0.12.0`, 43 rules, 141 tests).

---

## 1. Executive Thesis: The Great Inversion

In versions `v0.1.0` through `v0.12.0`, `pheng-compiler` evolved primarily as a **post-hoc Standard Philippine English linter and Western AI-slop detoxifier**. Corpus linguistics (ICE-PHI, Bautista, Llamzon, Borlongan) and empirical LLM-slop studies (Markey et al., 2024; Paech et al., 2026; Shaib et al., 2026) served as the core architecture, while DepEd curriculum principles entered in `v0.12.0` largely as an additive layer (`DISC009`, rejuicer notes, and one voice-model feature).

This blueprint executes a **foundational architectural inversion**:

1. **Philippine English Education is the Bedrock ("Bread and Butter").** Almost every educated Filipino reader and writer acquires, parses, evaluates, and produces English through twelve years of DepEd basic education followed by CHED general education. ICE-PHI documents the *empirical adult output* of that system; **DepEd English instruction is the generative cognitive operating system that creates it.**
2. **Every DepEd Topic is Both a Deterministic Rule and a True Model Goal.** Curriculum competencies are not merely background citations or defensive error traps. Every DepEd topic—from Grade 2 sentence completeness and Grade 4 basic sentence patterns to Grade 8 cohesive devices, Grade 9 parallelism and conditionals, Grade 10 technical/operational definitions, and SHS *Four Properties of a Well-Written Text*, *Eight Patterns of Development*, *Joos Speech Styles*, and *EAPP* academic genres—must operate simultaneously as:
   - an **empirical, deterministic verification primitive** (auditable AST/discourse metrics, zero-false-positive rules, corpus-calibrated scoring), and
   - a **positive, holistic communicative goal** that AI agents internalize *before, during, and after drafting* across every possible writing task.
3. **Empirical Determinism and Holistic Embodiment Work Together.** Post-hoc linting alone breeds Goodhart's Law compliance (synonym swapping, mechanical transition sprinkling, or artificial `"has already"` padding). Holistic prompting alone drifts back to Western RLHF defaults within three paragraphs. Combining **upstream DepEd cognitive blueprints**, **midstream deterministic AST/discourse verification**, **downstream pedagogical rejuicing**, and **verifiable curriculum evaluation/reward modeling** solves both failure modes simultaneously.

---

## 2. Deep Study of Philippine English Education (Grades 1–12 + Tertiary)

### 2.1 Pedagogical Philosophy & Cognitive Grounding

Four official frameworks define how English is taught and internalized in the Philippines:

1. **Enhanced Basic Education Act (RA 10533, 2013) & Language Arts and Multiliteracies Curriculum (LAMC, DepEd 2016):**
   - **Core Aim:** *Making meaning through language* to build **communicatively competent** (Canale & Swain, 1980: *Grammatical*, *Sociolinguistic*, *Discourse*, and *Strategic* competence) and **multiliterate** learners.
   - **Six Pedagogical Principles:** *Spiral Progression* (revisiting skills across grades at rising depth), *Interaction*, *Integration* (uniting reading, writing, listening, speaking, and viewing), *Learner-Centeredness*, *Contextualization*, and *Construction* (anchoring new information in prior reader schema).
   - **Common Underlying Proficiency (Cummins):** First-language (L1) competence in Tagalog, Cebuano, Ilocano, Bikol, Hiligaynon, or other Philippine languages supports L2 English acquisition rather than competing with it. Consequently, Filipino readers process English with L1-shaped cognitive expectations: explicit aspectual/temporal clarity (*na*, *pa*, *katatapos*), topic-comment fronting (context before main claim), explicit logical connectors, and consultative relational respect (*pakikipagkapwa*).

2. **MATATAG Curriculum English Shaping Paper (DepEd, August 2023):**
   - **Three Big Ideas:**
     1. *Oral language development* bridges foundational literacy.
     2. *Language is a tool for communication and for learning* across all disciplines.
     3. *Knowledge about language and culture develop simultaneously*, anchored in Filipino cultural identity.
   - **Three Organizing Domains:** **Language** (how the grammatical and pragmatic system works), **Literacy** (reading, writing, and multiliteracies), and **Text** (authentic spoken, written, and multimodal communication).
   - **Three Canonical Text-Type Macro-Categories:**
     - **Literary Texts** (stories, poems, drama, Philippine/regional/world literature)
     - **Informational Texts** (*Journalistic*: news, editorials, commentaries; *Academic/Expository*: explanations, scientific/historical essays)
     - **Transactional Texts** (functional real-world communication: instructions, notices, letters, emails, forms, procedures)
   - **The Receptive-to-Productive Pipeline:** DepEd explicitly teaches Filipino students to *read* texts by locating the exact structural anchors they are trained to *write* (Topic Sentence, Ordered Supporting Details, Transition Signals, Lexical Reiteration, Clincher/Conclusion). **When an AI violates DepEd composition structure—by dumping lists inside parentheses, stacking left-branching hyphenated modifiers, or tacking compressed `-ing` benefit tails onto long claims—it directly breaks the comprehension pipeline Filipino readers rely on.**

3. **Senior High School Core & Applied English (Grades 11–12):**
   - ***Reading and Writing Skills* (Core):** Codifies *Text as Connected Discourse*, *Outlining/Organizing Information*, the **Eight Patterns of Development**, the **Four Properties of a Well-Written Text** (*Organization*, *Coherence and Cohesion*, *Language Use*, *Mechanics*), *Critical Reading as Reasoning* (Claims of Fact/Policy/Value, Assertions, Counterclaims, Textual Evidence, Hypertext/Intertext), and *Purposeful Writing in the Disciplines and for Professions*.
   - ***Oral Communication in Context* (Core):** Operationalizes **Martin Joos's (1968) Five Speech Styles** (*Frozen*, *Formal*, *Consultative*, *Casual*, *Intimate*), Speech Acts, and Communicative Strategies (*Nomination, Restriction, Turn-taking, Topic Control, Topic Shifting, Repair, Termination*).
   - ***English for Academic and Professional Purposes (EAPP)* (Applied) & *Practical Research 1–2*:** Operationalizes discipline-specific academic structures, explicit thesis statements, summarizing/paraphrasing integrity, Reaction/Critique Papers, Concept Papers (*Definition, Explication, Clarification*), Position Papers, Survey/Field/Laboratory/Technical Reports, and Philippine thesis conventions.

4. **CHED General Education Core Course: *Purposive Communication* (CMO No. 20, s. 2013; Madrunio & Martin, 2018):**
   - Bridges Grade 12 into Philippine university and workplace prose through **World Englishes** (Kachru, 1985; Bautista, 2000; Martin, 2014).
   - Replaces colonial native-speakerism with **plurilinguistic, purpose-driven competence**: retaining educated Standard Philippine English identity locally while shifting cleanly into international peer-reviewed conventions when the venue requires it.

---

### 2.2 Complete DepEd Curriculum Topic Inventory → Deterministic Rules & Model Goals

Every topic explicitly taught across DepEd Key Stages 1–4 is mapped below to: (a) what Filipino readers expect, (b) how Western LLMs routinely break it, (c) the empirical deterministic check in `pheng-compiler`, and (d) the holistic goal models must internalize.

| Key Stage & Grade | Official DepEd Topic / Competency | Filipino Reader Expectation | Typical Western LLM Failure | Empirical Deterministic Rule / Primitive | Holistic Model Goal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **KS1 (G1–G3)** | Sentence vs. Fragment; Declarative/Interrogative/Imperative/Exclamatory; Capitalization & Terminal Punctuation | Complete, self-standing thoughts with calm punctuation | Dramatic exclamation marks (`!`), rhetorical body questions, verbless promo fragments | `MECH001` *(new)* Sentence boundary/fragment & comma-splice guard; `ACAD002` (`!`, body `?`) | Finish every thought cleanly as a complete sentence with restrained punctuation. |
| **KS1 (G2–G3)** | Basic Subject-Verb Agreement & Parts of Speech | Clean grammatical concord | Agreement slips in long modified subjects or `one of the` clauses | `LEX009` + `MECH002` *(new)* Core SVA & partitive concord | Keep subjects and finite verbs clearly matched across simple and complex clauses. |
| **KS1–2 (G3–G4)** | Basic Paragraph Unity ("One Idea" Rule: Topic Sentence + Supporting Details + Closing) | One controlling idea per paragraph; visible progression | Multi-topic walls, stray unrelated tail clauses, or fragmented 1-line micro-paragraphs | `ORG001` *(new)* Paragraph unity & controlling-idea coherence; `DISC004`; `DISC005` | Dedicate each paragraph to one clear controlling idea from topic sentence to clincher. |
| **KS2 (G4–G5)** | Five Basic Sentence Patterns (`S-IV`, `S-TV-DO`, `S-LV-C`, `S-TV-IO-DO`, `S-TV-DO-OC`) & Unpacked Clarity | Subject and main verb appear early; modifiers follow head nouns cleanly | Stacked left-branching hyphenated pre-modifiers burying the main verb; parenthetical list dumps | `DISC009` + AST `subject_verb_distance` & `nominal_compression_per_100` | Anchor every sentence on a clean `S-TV-DO` or `S-LV-C` core and unpack dense modifiers post-nominally. |
| **KS2 (G4–G6)** | Simple, Compound (FANBOYS), and Complex Sentences (Subordination) | Balanced syntactic variety serving meaning | Either clipped 3-sentence choppy staccato (`DISC005`) or overloaded 45-word run-on chains | `DISC005`; `AI005` (length CV); AST `sentence_structure_class` & `clause_load` | Vary simple, compound, and complex structures naturally to match idea weight, never flat monotony. |
| **KS2 (G4–G6)** | Expository Text Types (Enumeration-Description, Recount, Procedural, Cause-Effect, Comparison-Contrast) | Text structure mirrors the communicative job | Generic corporate essay boilerplate regardless of task | **Pattern-of-Development Blueprint Engine** *(new)* + `DISC009` clean enumeration endings | Match paragraph and transition structure explicitly to the task's DepEd expository text type. |
| **KS2 (G5–G6)** | Verb Tenses, Perfect Aspect, & Tense Consistency | Clear distinction between completed, ongoing, and past-anchored states | Unmotivated tense flips, present perfect + `yesterday`, or artificial padding | `TENSE001` *(refactored)*, `TENSE002`, `TENSE006`, `LEX007` | Anchor sequential/historical states accurately while allowing clean timeless present exposition. |
| **KS2–3 (G6–G7)** | Active vs. Passive Voice in Context | Active voice for clear responsibility; passive voice for institutional/scientific neutrality | Awkward agentless evasiveness or hyper-casual chat voice in institutional prose | `voice_model.py` (`passive_institutional_ratio` calibrated by profile) + Register Blueprints | Choose active or passive voice intentionally to match agency and register expectations. |
| **KS3 (G7–G8)** | Eliminating Run-Ons, Comma Splices, & Unpaced `so` Chains | Crisp sentence boundaries separating cause from effect | Long sentences glued by `, so ...`, bare `so <NP> <V>`, or `, which enables...` tails | `DISC006`, `DISC008`, `MECH001` *(new)* | Give causes and consequences their own paced sentences rather than tacking payoff clauses onto sentence tails. |
| **KS3 (G8 Q1)** | Transition Signals & Signals of Coherence (Additive, Causative, Contrastive, Sequential, Exemplifying, Concessive) | Job-tagged transitions that genuinely signal logical turns | Zero signposting across long essays OR mechanical repetition (`Additionally, ... Additionally,`) | `DISC003` *(upgraded with Transition Role Engine)* + `voice_model.py` transition-role diversity | Use each transition for its exact logical job; leave genuinely new sub-topics bare; never repeat markers back-to-back. |
| **KS3 (G8 Q2)** | Opinion-Marking Signals & Fact vs. Opinion Distinction | Transparent epistemic boundaries between verified fact and viewpoint | Sweeping RLHF certainty (`undeniably proves`, `game-changer`) or vague hearsay (`they say`) | `ACAD001`, `TENSE003`, `LANG001` *(new)* Claim-epistemic calibration | Separate verified facts, empirical inferences, and viewpoints transparently with accountable framing. |
| **KS3 (G8 Q3)** | Cohesive Devices (Halliday & Hasan: Reference, Substitution, Ellipsis, Conjunction, **Lexical Reiteration**) | Exact head-noun repetition across adjacent sentences; unambiguous pronouns | Unattended `This proves...` / `It unlocks...`; parenthetical dumps avoiding follow-up sentences | `COH001` *(new)* Lexical reiteration & pronoun-antecedent clarity; `ACAD002` unattended `This` | Carry key nouns forward across sentence boundaries (`defines six profiles. The six profiles are...`) and keep every pronoun anchored. |
| **KS3 (G8–G9)** | Modals (Permission, Obligation, Possibility, Necessity) & Politeness | Accurate deontic/epistemic modality; courteous consultative tone | Unconditioned hedging `would` on facts (`TENSE007`), abrupt commands (`PRAG001`), or `can able to` (`TENSE004`) | `TENSE007`, `TENSE004`, `PRAG001`, `PRAG005`, `ACAD004` (mandative subjunctive) | Express obligation, possibility, and requests with exact modal semantics and respectful Filipino courtesy. |
| **KS3 (G8–G9)** | Verbals (Gerunds, Participles, Infinitives) & Modifier Placement | Clean participial/gerund syntax without dangling modifiers | Trailing participial payoff clichés (`allowing teams to...`) and dangling openers | `syntax.py` *(upgraded verbal disambiguator)*, `DISC008`, `MECH003` *(new)* Dangling/misplaced modifier check | Use gerunds, participles, and infinitives accurately without dangling modifiers or trailing AI fluff. |
| **KS3 (G8–G9)** | Direct & Reported Speech (Journalistic & Academic Attribution) | Accountable attribution (`According to...`, `reportedly`) | Unattributed rumors (`some say`) or dramatic synthetic contrasts (`many people assume`) | `TENSE003`, `AI002` (phantom foils) | Attribute sources cleanly and directly without inventing strawman opponents. |
| **KS3 (G9)** | Conditionals (Zero, First, Second, Third) & Topic-Comment Fronting | Conditions and causes fronted cleanly before conclusions | Burying long `because`/`provided that`/`if` clauses at the end of 30+ word sentences | `TENSE005` + conditional consistency checks | Front consequential conditions and causes early so readers parse the governing frame first. |
| **KS3 (G9–G10)** | Parallelism (Balanced Words, Phrases, Clauses) | Grammatical symmetry in lists and paired comparisons | Faulty mixed-form lists OR synthetic 3-item buzzword tricolons (`AI004`) | `MECH004` *(new)* Faulty parallelism detector; `AI004` calibrated to protect true DepEd parallelism | Keep coordinated items grammatically parallel without resorting to hollow buzzword triads. |
| **KS3 (G10)** | Assertions vs. Opinions; Claims of Fact, Policy, & Value; Argumentation | Evidence-grounded claims with fair counterclaims | Strawman contrasts (`not just X—it is Y`), hype adjectives, unsupported absolutes | `AI001`, `AI002`, `AI005`, `ACAD001`, `LANG001` *(new)* | Argue through direct claims, concrete evidence, and fair counterclaims—never theatrical foils or hype. |
| **KS3 (G10 Q4)** | Technical, Operational, & Expanded Definitions | Clear genus + differentia + operational scope when introducing terms | Vague metaphorical hand-waving (`a rich tapestry of...`) or undefined acronyms | `MECH005` *(new)* Acronym first-use expansion + Definition Pattern Blueprint | Define technical terms precisely by class, mechanism, and operational scope; spell out unfamiliar acronyms first. |
| **KS4 (SHS RWS)** | Four Properties of a Well-Written Text (*Organization*, *Coherence & Cohesion*, *Language Use*, *Mechanics*) | Holistic alignment across all four composition pillars | Passing surface grammar while failing organization, cohesion, or register | **Primary 4-Pillar Compiler Taxonomy & Dual Holistic Rubric** (`models.py`, `compiler.py`) | Balance all four DepEd properties simultaneously in every draft. |
| **KS4 (SHS RWS)** | Eight Patterns of Development (*Narration, Description, Definition, Exemplification/Classification, Comparison-Contrast, Cause-Effect, Problem-Solution, Persuasion*) | Predictable, transparent logical architecture matching reader purpose | Flat generic LLM 5-bullet summaries regardless of prompt | `get_writing_blueprint(profile, pattern)` + pattern-aware discourse checks | Structure every response intentionally using the DepEd pattern that best serves the reader's question. |
| **KS4 (SHS Oral Comm)** | Martin Joos's Five Speech Styles (*Frozen, Formal, Consultative, Casual, Intimate*) & Communicative Strategies | Exact register calibration for social distance and medium | Patronizing `Mabuhay!`, unsolicited Taglish (`po`, `muna`), or stiff clerical archaisms (`as per`, `herewith`) | 6 Register Profiles mapped explicitly to Joos styles; `PUR001–003`, `PRAG001–005` | Speak in the exact speech style the relationship demands—consultative warmth in chat, formal precision in institutions. |
| **KS4 (SHS EAPP & Research)** | Thesis Statements, Summarizing/Paraphrasing Integrity, Critique, Concept Paper, Position Paper, Technical/Research Reports | Genuine synthesis in own structure; objective discipline-appropriate tone | Shallow Mad-Libs synonym patching (`AI006`), colloquial informality (`ACAD002`), uncalibrated boosting (`ACAD001`) | `AI006` *(expanded to cover `DISC006`/`DISC009`)*, `ACAD001–005`, EAPP Genre Blueprints | Synthesize and rewrite ideas structurally from first principles rather than patching surface words. |
| **Tertiary (CHED CMO 20)** | *Purposive Communication* & World Englishes (ICE-PHI Acrolect vs. International Venue) | Respect for educated Philippine English locally; seamless global intelligibility abroad | Stigmatizing legitimate PhEng (`avail of`, `for your reference`) OR leaking local false friends into international journals | `LEX002–008` + ICE-PHI whitelist + `academic` vs. `academic-intl` separation (`ACAD003`, `ACAD005`) | Write proud, natural Standard Philippine English locally and switch seamlessly to international journal norms when needed. |

---

## 3. Resolving the Three Philosophical Tensions

To embody DepEd Philippine English holistically across *all possible AI agent writing*, the architecture explicitly resolves three design tensions:

### 3.1 Spiral Progression vs. "Grade-School Essay Caricature"
A naive DepEd linter might force every paragraph to begin with `First,`, `Second,`, `Furthermore,`, and `Consequently,`, turning an executive memo or software architecture explanation into a stiff high-school composition.
- **Architectural Resolution:** Honor DepEd's own **Spiral Progression** principle.
  - **The Universal Bedrock (All Registers):** Sentence unity (one clear communicative job), short subject-to-verb distance, unpacked head nouns, grammatical precision, clear pronoun/noun reference, zero AI theatricality, and respectful pragmatics.
  - **Register-Graduated Surface Expression:** Transitions are *earned by logical turns*, never sprinkled mechanically. Genuine new sub-topics open bare; continuity is carried quietly by **lexical reiteration** (*"defines six profiles. The six profiles are..."*); formal signposts appear when adding, contrasting, or concluding an argument; `terse` microcopy stays at crisp `S-TV-DO` kernel clarity.

### 3.2 Empirical Determinism vs. Holistic Embodiment (Anti-Goodhart Architecture)
Purely subtractive rule scoring (`100 - error_penalties`) rewards empty compliance and invites gaming (e.g., inserting `"has already"` to satisfy `TENSE001`, or swapping synonyms to dodge `AI001`).
- **Architectural Resolution:** Pair **Zero-Violation Deterministic Gating** with **Positive DepEd Craft Measurement** and **Upstream Generative Framing**:
  1. **Upstream:** Agents plan *Text Type → Pattern of Development → Joos Speech Style → Paragraph Blueprint* before writing.
  2. **Midstream:** Deterministic AST/discourse rules catch structural, mechanical, and AI-slop violations with exact spans.
  3. **Positive Rubric + Statistical Voice Model:** Measures positive DepEd traits (lexical reiteration, subject-verb clarity, balanced clause complexity, transition-role diversity, nominal end-weight) calibrated strictly against external Filipino human writing.
  4. **Anti-Goodhart Enforcement (`AI006`):** Blocks shallow skeleton-preserving patches across rhetorical, causal-compression, and nominal-packing rewrites.

### 3.3 Prescriptive Classroom Drills vs. Endonormative Standard Philippine English
Older classroom drills occasionally stigmatized institutionalized Philippine English forms alongside genuine grammatical errors.
- **Architectural Resolution (Gonzalez, 1983; Bautista, 2000; CHED CMO 20, s. 2013):**
  - **Tier A — Universal Grammatical/Mechanical Errors (Flagged Across All Profiles):** `equipments`, `could of`, `did not went`, `open the light`, comma splices, faulty parallelism, dangling modifiers, British orthography drift.
  - **Tier B — Acrolectal Philippine English Features (Protected Locally):** `avail of`, `for your reference`, `in the meantime`, `please be guided accordingly`, `based from`, `majority of`, and local thesis `wherein`/`the researcher` in `academic`.
  - **Tier C — International Venue Calibration (`academic-intl`):** Advisory shifts (`in which`, `this study`, `the majority of`, `fill out`, `based on`, `master's`) for global peer-reviewed copyediting without erasing Filipino clarity and paced consequence.

---

## 4. Target System Architecture: Four Synchronized Layers

To ensure the DepEd–PhEng philosophy is both **empirically deterministic** and **holistically embodied in all possible AI agent writing**, `pheng-compiler` evolves into a four-layer closed-loop system:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 1: GENERATIVE COGNITIVE ARCHITECTURE (Upstream — Before Drafting)     │
│  • DepEd-PhEng Philosophy & Curriculum Primer (Portable Agent Skill + CLI)   │
│  • Pattern-of-Development & Joos Speech-Style Blueprints (8 Patterns × 6)   │
│  • MCP Prompts (`prompts/list`, `prompts/get`) + `get_writing_blueprint`    │
│  • Prompt/Rule Exporters (`pheng export-prompt` for AGENTS.md/Cursor/etc.)  │
└───────────────────────────────────────┬──────────────────────────────────────┘
                                        ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 2: DETERMINISTIC DEPED-PHENG ENGINE (Midstream — Compilation)         │
│  • Dual Taxonomy: 4 DepEd Pillars (Primary) + 7 Legacy Families (Compat)    │
│  • DepEd AST & Discourse Graph (`syntax.py`, `discourse_ast.py`):           │
│      - True verbal disambiguation (Gerund / Participle / Infinitive / Fin.) │
│      - S-V distance, clause-load, sentence class, parallelism, boundaries   │
│      - Lexical reiteration, pronoun clarity, transition-role sequence       │
│      - Paragraph unity & acronym first-use tracking                         │
│  • Expanded Rule Registry (43 refactored + 7 new DepEd rules = ~50 rules)   │
│  • Dual ScoreBreakdown: Gate Compliance (0–100) + 4-Pillar Holistic Rubric  │
│  • Positive-Weighted Voice Model (expanded human DepEd/PH vs. LLM corpus)   │
└───────────────────────────────────────┬──────────────────────────────────────┘
                                        ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 3: PEDAGOGICAL REJUICER & SESSION MASTERY (Downstream — Coaching)     │
│  • Receptive-to-Productive Diagnostic Coaching keyed to DepEd Pillars/Goals │
│  • Rewritten DepEd-Exemplary Register Briefs (all 6 profiles verified)      │
│  • Anti-Goodhart Diff Gate (`AI006` covering `AI001/002`, `DISC006/008/009`)│
│  • Per-Pillar Session Mastery & Drift Telemetry (`CompileSession`)          │
└───────────────────────────────────────┬──────────────────────────────────────┘
                                        ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 4: MODEL LEARNING & EMPIRICAL VERIFICATION (Offline / Evaluation)     │
│  • DepEd-PhEng Curriculum Benchmark Suite (`pheng eval`) across all KS1–4   │
│  • Frozen External Human Controls (0% FP invariant across DepEd/News/Acad)  │
│  • Verifiable Deterministic Reward API (`score_for_rlvr`) for DPO/GRPO/SFT  │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Detailed Technical Blueprint by Subsystem

### 5.1 Core Data Model & 4-Pillar DepEd Taxonomy (`models.py`, `compiler.py`)

Introduce `DepEdPillar` and `DepEdKeyStage` as first-class types in `models.py` (while keeping `RuleFamily` intact for backward compatibility):

```python
class DepEdPillar(str, Enum):
    """DepEd SHS Reading & Writing Skills: Four Properties of a Well-Written Text."""
    ORGANIZATION = "organization"
    COHERENCE_COHESION = "coherence_cohesion"
    LANGUAGE_USE = "language_use"
    MECHANICS = "mechanics"

class JoosSpeechStyle(str, Enum):
    """DepEd SHS Oral Communication in Context: Martin Joos (1968) Speech Styles."""
    FROZEN = "frozen"
    FORMAL = "formal"
    CONSULTATIVE = "consultative"
    CASUAL = "casual"
    INTIMATE = "intimate"

class DevelopmentPattern(str, Enum):
    """DepEd SHS Reading & Writing Skills: Eight Patterns of Development."""
    NARRATION = "narration"
    DESCRIPTION = "description"
    DEFINITION = "definition"
    EXEMPLIFICATION_CLASSIFICATION = "exemplification_classification"
    COMPARISON_CONTRAST = "comparison_contrast"
    CAUSE_EFFECT = "cause_effect"
    PROBLEM_SOLUTION = "problem_solution"
    PERSUASION = "persuasion"
```

Every `RuleMetadata` instance MUST declare:
- `deped_pillar: DepEdPillar`
- `deped_competency: str` (e.g., `"KS3-G8-Q1: Signals of Coherence & Transition Signals"`)
- `deped_goal: str` (positive mastery statement the model is learning, e.g., `"Use explicit, role-accurate transitions to connect logical turns across paragraphs."`)

#### Complete Mapping of Existing 43 + New 7 Rules to DepEd's Four Pillars

- **Pillar 1 — Organization (`organization`):**
  - Existing: `DISC001` (Contextual Framing), `DISC004` (Prose Synthesis vs. Bullet Bloat), `DISC007` (Register Momentum Stability), `DISC009` (Sentence Unity, Unpacked Modifiers & Clean Enumerations), `PRAG004` (Formal Advisory Closing), `TENSE005` (Topic-Comment Context Fronting).
  - New: `ORG001` *(Paragraph Unity & Overloaded Topic-Drift Guard — DepEd KS2–SHS "One Idea" Rule)*.

- **Pillar 2 — Coherence & Cohesion (`coherence_cohesion`):**
  - Existing: `DISC003` *(upgraded: Transition Signal Presence + Transition Role Discipline)*, `DISC005` (Clause Integration vs. Clipped Parataxis), `DISC006` (Paced Consequence vs. Colloquial/Bare `so`), `DISC008` (Paced Cause-Effect vs. Trailing Payoff Tails), `TENSE001` *(refactored: Ambiguous Past/State-Change Sequence Anchoring)*, `TENSE002` (Tense Consistency Across Clauses).
  - New: `COH001` *(Reference & Lexical Cohesion Clarity — Unattended Sentence-Initial Demonstratives & Ambiguous Pronoun Chains across formal/technical/academic registers, grounded in DepEd G8 Q3 & Halliday & Hasan, 1976)*.

- **Pillar 3 — Language Use (`language_use`):**
  - Existing: `AI001` (Direct Concrete Expression vs. Western Hype), `AI002` (Direct Claims vs. Phantom Foils), `AI004` (Varied Cadence vs. Hollow Tricolon Padding), `AI005` (Rhythmic Variety & Concrete Diction vs. RLHF Buzzwords), `AI006` (Structural Paraphrasing Integrity — EAPP Summarizing/Rewriting), `AI007` (Holistic PhEng Voice Alignment), `PUR001`, `PUR002`, `PUR003` (Monolingual Acrolect & Culturally Respectful Framing), `PRAG001`, `PRAG003`, `PRAG005` (Consultative/Formal Joos Speech Style Appropriateness), `LEX003` (Conciseness vs. Wordiness), `TENSE003` (Accountable Evidentials), `TENSE007` (Accurate Modality vs. Unconditioned `would`), `ACAD001`, `ACAD002`, `ACAD003`, `ACAD005` (Academic Stance, Formal Diction, Venue-Appropriate Lexis).
  - New: `LANG001` *(DepEd G8–G10 Fact/Opinion/Assertion Calibration — catches ungrounded dogmatic absolutes & hyperbole outside academic registers in `general`/`formal`/`technical` without flagging hedged or evidence-cited claims)*.

- **Pillar 4 — Mechanics (`mechanics`):**
  - Existing: `AI003` (American-Aligned PhEng Spelling), `LEX002` (RA 10535 PHT & BP Blg. 8 Metric Conventions), `LEX004`, `LEX005`, `LEX006`, `LEX007`, `LEX008`, `LEX009` (Standard Grammar, Mass Nouns, Prepositions, Verb Morphology, Transitive Complements, Partitive Concord), `TENSE004`, `TENSE006`, `TENSE008` (Standard Idiomatic Syntax & Temporal Mechanics), `ACAD004` (Mandative Subjunctive).
  - New:
    - `MECH001` *(DepEd KS1–3 Sentence Boundaries: Comma Splices & Unintended Body Fragments)*
    - `MECH002` *(DepEd KS1–2 Core Subject-Verb Agreement beyond `one of the`)*
    - `MECH003` *(DepEd G8–9 Dangling Participial Modifiers & Extreme Subject-Verb Separation)*
    - `MECH004` *(DepEd G9–10 Faulty Grammatical Parallelism in Coordinated Series)*
    - `MECH005` *(DepEd SHS Mechanics: Unintroduced Non-Standard Acronyms on First Mention)*

#### Dual `ScoreBreakdown` Output
`ScoreBreakdown` reports:
- `overall: int` (`0–100`, weighted across the 4 DepEd Pillars)
- `by_deped_pillar: dict[str, int]` (`organization`, `coherence_cohesion`, `language_use`, `mechanics`)
- `by_family: dict[str, int]` (legacy 7 families preserved for backward compatibility)
- `holistic_rubric: DepEdRubricReport` — a positive 4-pillar craft summary (`0–100` per pillar) combining deterministic gate status with positive DepEd structural metrics (lexical reiteration, S-V clarity, clause diversity, transition-role diversity, nominal end-weight, and corpus `voice_model` alignment).

---

### 5.2 DepEd-Native AST & Discourse Primitives (`syntax.py`, `discourse_ast.py`, `stylometry.py`)

Before adding new rules, upgrade the zero-dependency syntactic and discourse engine so every rule rests on accurate, shared structural primitives:

1. **Verbal Disambiguation in `syntax.py` (Fixing the `TENSE001` Root Cause):**
   - Properly classify **gerunds** (preposition/determiner/possessive + `-ing`, or subject-position `-ing` before a finite verb, e.g., *"Tracking session momentum prevents drift"*), **attributive/predicate participles** (*"hyphenated modifiers"*, *"calibrated weights"*), and **infinitives** (`to + base_verb`) as `is_finite=False`.
   - Restrict `TENSE001` strictly to **multi-event narrative or state-change past/mixed sequences** (`past_simple` chains with 3+ distinct dynamic verbs across 2+ clauses and zero temporal/aspectual anchors) so clean present-tense DepEd expository prose (*"The parser scans blocks, masks code, and emits tokens."*) NEVER requires artificial `"has already"` padding.

2. **Sentence-Level DepEd Structural Metrics (`SentenceAnalysis`):**
   - `sentence_class`: `"fragment" | "simple" | "compound" | "complex" | "compound_complex"`
   - `finite_clause_count: int`
   - `subject_verb_distance: int` (token count from clause subject start to first finite verb; flags deeply buried verbs while excluding fronted adverbial clauses like *"Because X, the system..."*)
   - `has_comma_splice: bool` (two full finite independent clauses joined solely by a comma without a coordinator/subordinator)
   - `opening_transition_role: str` (`sequence`, `additive`, `contrastive`, `resultative`, `exemplifying`, `concessive`, `emphatic`, `summary`, `bare`)

3. **Paragraph & Document-Level DepEd Discourse Graph (`discourse_ast.py`):**
   - **Lexical Reiteration Ratio:** Fraction of adjacent sentence pairs within a paragraph that carry forward at least one content noun lemma or clear synonymous/hyponymic anchor from the preceding sentence (Halliday & Hasan, 1976).
   - **Paragraph Topic-to-Body Unity:** Content-lemma overlap between the paragraph's topic sentence (first or second sentence) and its supporting/concluding sentences.
   - **Transition Role Sequence & Discipline:** Tracks opening roles across sentences and paragraphs—catching back-to-back identical additive openers (`Additionally, ... Additionally,`), verifying logical diversity, and respecting bare openings on genuinely distinct sub-topics.
   - **Acronym Registry:** Tracks introduced expansions (`Department of Education (DepEd)`) against first occurrences across the document.
   - **Parallelism Structure Inspector:** Extracts coordinated series (`A, B, and C`) and checks head POS / verbal-form symmetry (`VBG` vs. `to + VBP` vs. `NP`) while explicitly shielding valid DepEd parallelism from `AI004` false triggers.

---

### 5.3 Positive-Weighted Corpus Voice Model (`voice_model.py`, `calibrate_voice_model.py`)

Shift `voice_model.py` from an AI-negatives-heavy classifier (12 negative features / 3 positive) to a **balanced DepEd-PhEng structural alignment model**:

- **New Positive DepEd Features:**
  1. `lexical_reiteration_ratio` (explicit Halliday & Hasan noun carryover across adjacent sentences)
  2. `mean_sv_clarity` (inverse normalized subject-verb distance — DepEd `S-TV-DO` / `S-LV-C` directness)
  3. `transition_role_diversity` (normalized entropy across distinct DepEd transition roles when transitions are present)
  4. `clause_structure_balance` (healthy mix of simple, compound, and complex sentences—penalizing both 100% clipped simple staccato and 100% bloated multi-tail sentences)
  5. `clean_enumeration_ratio` (enumerations that close cleanly vs. overloaded/parenthetical dumps)
- **Expanded Calibration & Strictly Held-Out External Benchmark Corpus:**
  - Expand training set from 18 passages to **≥ 40 external passages** (20+ Human Filipino prose across DepEd official advisories/SLMs, *Philstar*, *Inquirer*, *BusinessWorld*, *Manila Bulletin*, BSP/NEDA/SC, UP/DLSU/Ateneo/UST/CPU theses & Philippine journals vs. 20+ raw LLM outputs from Gemini, ChatGPT, Claude, and open models on matched topics).
  - Expand **strictly held-out human controls** to **≥ 10 real external Filipino passages** spanning all 6 registers, enforcing a mandatory **`0%` false-positive invariant** (`p_ai < 0.72` AND zero strict-mode false errors on clean human controls) in CI tests!

---

### 5.4 Holistic Embodiment Across *All Possible AI Agent Writing* (Upstream, Downstream, & Delivery)

To ensure that **any AI agent**—whether using MCP, CLI, system prompts, agent skills, or fine-tuning—embodies DepEd Philippine English natively rather than patching errors after the fact:

1. **Rewrite All Six `RegisterBrief` Exemplars + Add 8 Pattern-of-Development Blueprints (`rejuicer.py`, `blueprints.py`):**
   - Rewrite every `exemplar_good` (`general`, `formal`, `technical`, `terse`, `academic`, `academic-intl`) so each explicitly models DepEd sentence unity, lexical reiteration, unpacked clarity, Joos speech-style precision, and earned transitions—verified `100/100 PASS` (`strict=True`) AND `pheng_alignment >= 80/100`.
   - Map each profile explicitly to its **Joos Speech Style** and **MATATAG Text Type**.
   - Provide **8 Pattern-of-Development Blueprints** (Narration, Description, Definition, Exemplification/Classification, Comparison-Contrast, Cause-Effect, Problem-Solution, Persuasion) plus **EAPP Professional/Academic Genre Blueprints** (Critique, Concept Paper, Position Paper, Technical Report, IMRaD Paper, Office Memo), each specifying:
     - Macro-structure moves (Topic → Body → Clincher)
     - Preferred DepEd transition signals (and anti-repetition rules)
     - Native good/bad contrastive micro-exemplars

2. **MCP Server Evolution (`mcp_server.py`):**
   - Expose **MCP Native Prompts** (`prompts/list`, `prompts/get`) so MCP-compatible agents can load the DepEd–PhEng philosophy directly into their system/task context:
     - `deped_pheng_drafting_protocol` (parameterized by `profile`, `pattern`, `genre`)
     - `deped_pheng_holistic_revision` (receptive-to-productive 4-pillar revision guide)
   - Add two new MCP tools alongside `check_pheng`, `explain_rule`, `list_rules`, `get_register_brief`:
     - `get_writing_blueprint(profile, pattern?, genre?)` — returns the complete upstream cognitive plan (Joos style, MATATAG text type, DepEd 4-pillar goals, pattern moves, signal vocabulary, and verified exemplars).
     - `get_curriculum_map(pillar?, key_stage?)` — exposes the structured DepEd K–12 / MATATAG / SHS / CHED curriculum-to-rule knowledge graph so agents can study and reason over the exact goals they are being held to.

3. **Universal Portable Agent Artifacts (Directly in Repo, Zero Drift):**
   - **`pheng export-prompt --target <system|agents-md|skill|cursor>` CLI command:** Compiles a concise, token-efficient, authoritative prompt/skill directly from the live Python curriculum registry so documentation, skills, and compiler rules NEVER diverge.
   - **Ship a First-Class Portable Agent Skill (`skills/deped-pheng-writer/SKILL.md`):** Drop-in skill usable in Antigravity, Claude Code, Codex, Cursor, and custom agent frameworks that teaches any agent the 4-step DepEd writing cycle (*Plan Pattern & Joos Style → Draft with Sentence Unity & Lexical Reiteration → Compile via `pheng` → Holistic Pillar Revision*).

4. **Pedagogical Rejuicer & Expanded Anti-Goodhart Gate (`rejuicer.py`, `session.py`):**
   - Rejuicer feedback groups diagnostics by **DepEd Pillar**, quotes the **DepEd Competency & Positive Goal**, selects the appropriate **Rewrite Scope**, and supplies **Receptive-to-Productive coaching** (why a Filipino reader trips here and how the target structure reads smoothly).
   - Expand `AI006` shallow-patch guard to cover `DISC006` and `DISC009` in addition to `AI001`, `AI002`, `DISC008`, `PUR003`, `ACAD001`.
   - Track **per-pillar mastery trends** inside `CompileSession.session_momentum()` so long multi-turn conversations surface exactly which DepEd property is decaying.

5. **Model Learning, Benchmarking, & RLVR Readiness (`eval.py` / `pheng eval`):**
   - Build a deterministic **DepEd–PhEng Curriculum Evaluation Suite** covering every Key Stage 1–4 competency across all 6 profiles and 8 Patterns of Development.
   - Expose a clean Python reward interface (`evaluate_for_training(text, profile, pattern) -> RewardBreakdown`) combining deterministic 4-pillar gate compliance, positive structural craft score, and corpus-calibrated `voice_model` alignment—ready to serve as a verifiable reward function for SFT curation, DPO preference filtering, or RLVR (GRPO) post-training of future models!

---

## 6. Phased Implementation Roadmap (Clean, Rollback-Safe Releases)

Each phase ships as a self-contained, test-verified, tagged release so `v0.12.0` (`7ac6275`) and every intermediate milestone remain safe rollback points.

### Phase 1 — `v0.13.0`: DepEd Core Data Model, AST Verbal/Discourse Primitives, & `TENSE001`/`DISC003` Refactor
- **Scope:**
  - Add `DepEdPillar`, `JoosSpeechStyle`, `DevelopmentPattern` to `models.py`; require `deped_pillar`, `deped_competency`, `deped_goal` on all 43 existing rules.
  - Upgrade `ScoreBreakdown` with `by_deped_pillar` + `holistic_rubric` (backward-compatible JSON & human output).
  - Upgrade `syntax.py` verbal disambiguator (Gerund/Participle/Infinitive/Finite) and sentence-level DepEd primitives (`sentence_class`, `subject_verb_distance`, `opening_transition_role`, `has_comma_splice`).
  - Create `discourse_ast.py` (lexical reiteration ratio, paragraph topic-body unity, transition-role sequence, acronym tracker).
  - Refactor `TENSE001` so clean timeless present DepEd exposition never triggers false positives; upgrade `DISC003` with DepEd transition-role discipline (catching duplicate back-to-back additive markers while honoring bare new sub-topics).
- **Exit Gate:** All 141 existing tests updated/passing + ≥ 30 new unit tests; `0%` false positives on `EXT-01`..`EXT-03` and held-out human controls.

### Phase 2 — `v0.14.0`: Full DepEd Curriculum Rule Expansion (`ORG001`, `COH001`, `LANG001`, `MECH001–MECH005`)
- **Scope:**
  - Implement the 7 new deterministic DepEd rules covering remaining K–12 / MATATAG / SHS competencies:
    - `ORG001` (Paragraph Unity / Controlling-Idea Drift)
    - `COH001` (Reference & Lexical Cohesion Clarity)
    - `LANG001` (Fact/Opinion/Assertion Epistemic Calibration)
    - `MECH001` (Comma Splices & Unintended Body Fragments)
    - `MECH002` (Core Subject-Verb Agreement)
    - `MECH003` (Dangling Participial Modifiers & Extreme S-V Separation)
    - `MECH004` (Faulty Parallelism — while updating `AI004` to protect true DepEd parallelism)
    - `MECH005` (Acronym First-Use Introduction)
  - Calibrate profile severities across all 6 profiles (honoring Joos Speech Styles & Spiral Progression).
- **Exit Gate:** Zero false positives on all frozen external Filipino human controls; comprehensive positive/negative test suite per new rule.

### Phase 3 — `v0.15.0`: Positive-Weighted DepEd Voice Model & Expanded External Philippine Corpus
- **Scope:**
  - Add the 5 positive DepEd structural features to `voice_model.py` (`lexical_reiteration_ratio`, `mean_sv_clarity`, `transition_role_diversity`, `clause_structure_balance`, `clean_enumeration_ratio`).
  - Expand `scripts/calibrate_voice_model.py` with verified external Filipino human prose (≥ 20 training + ≥ 10 strictly held-out passages across DepEd, news, government, law, local & international Philippine scholarship) vs. ≥ 20 multi-LLM raw outputs.
  - Recalibrate `voice_weights.json` and document exact feature weights, separation margins, and `0%` held-out human false-positive verification.
- **Exit Gate:** Held-out human Filipino prose achieves `0%` FP (`p_ai < 0.72`, mean PhEng alignment `>= 80/100`) while raw multi-LLM prose separates cleanly.

### Phase 4 — `v0.16.0`: Holistic Agent Embodiment (Blueprints, Rewritten Exemplars, MCP Prompts, Portable Skill & Prompt Exporter)
- **Scope:**
  - Rewrite all 6 `RegisterBrief` `exemplar_good` passages around DepEd unity, lexical reiteration, and Joos speech-style authenticity; verify all 6 pass `strict=True` (`100/100`) AND `pheng_alignment >= 80/100`.
  - Add `blueprints.py` with all 8 DepEd Patterns of Development + SHS EAPP genre blueprints.
  - Upgrade `rejuicer.py` to pillar-grouped pedagogical coaching; expand `AI006` anti-shallow-patch guard to `DISC006` & `DISC009`; add per-pillar session mastery tracking in `session.py`.
  - Upgrade `mcp_server.py` with `prompts/list`, `prompts/get`, `get_writing_blueprint`, and `get_curriculum_map`.
  - Add `pheng export-prompt` CLI command and generate `skills/deped-pheng-writer/SKILL.md`.
- **Exit Gate:** End-to-end tests proving an agent using `get_writing_blueprint` + `check_pheng` + `CompileSession` converges cleanly across all 6 profiles and 8 patterns.

### Phase 5 — `v1.0.0`: Curriculum Evaluation Harness, RLVR Reward API, & Complete Documentation Overhaul
- **Scope:**
  - Ship `pheng eval` DepEd–PhEng Curriculum Benchmark Suite & Report Card (grade any LLM's outputs across KS1–KS4 competencies and 4 DepEd Pillars).
  - Expose deterministic `evaluate_for_training()` reward API for SFT/DPO/GRPO workflows.
  - Update `README.md`, `docs/linguistic-foundation.md`, `docs/rule-reference.md`, `docs/agent-integration.md`, `docs/references.md`, and `docs/evolution-log.md` to reflect the complete DepEd-first architecture.
- **Exit Gate:** Full test suite green, external human benchmark `0%` FP verified, documentation 100% synchronized with registry metadata.

---

## 7. Authoritative Curriculum & Scholarly References

1. **Republic Act No. 10533 (2013).** *Enhanced Basic Education Act of 2013.* Congress of the Philippines.
2. **Department of Education (DepEd) (2016).** *K to 12 Curriculum Guide: English (Grade 1 to Grade 10) — Language Arts and Multiliteracies Curriculum (LAMC).* Pasig City: DepEd.
3. **Department of Education (DepEd) (2023).** *MATATAG Curriculum: English Shaping Paper and English Curriculum Guides (Grades 2–10).* Pasig City: Bureau of Curriculum Development, DepEd.
4. **Department of Education (DepEd) (2016/2020).** *Senior High School Core Curriculum Guides & MELCs: Reading and Writing Skills; Oral Communication in Context.* Pasig City: DepEd.
5. **Department of Education (DepEd) (2016/2020).** *Senior High School Applied Track Curriculum Guides & MELCs: English for Academic and Professional Purposes (EAPP); Practical Research 1 & 2.* Pasig City: DepEd.
6. **Commission on Higher Education (CHED) (2013).** *CHED Memorandum Order (CMO) No. 20, Series of 2013: General Education Curriculum — Purposive Communication.* Quezon City: CHED.
7. **Madrunio, M. R., & Martin, I. P. (2018).** *Purposive Communication: Using English in Multilingual Contexts.* C & E Publishing.
8. **Canale, M., & Swain, M. (1980).** Theoretical bases of communicative approaches to second language teaching and testing. *Applied Linguistics*, 1(1), 1–47.
9. **Joos, M. (1968).** *The Five Clocks.* Harcourt, Brace & World.
10. **Halliday, M. A. K., & Hasan, R. (1976).** *Cohesion in English.* Longman.
11. **Llamzon, T. A. (1969).** *Standard Filipino English.* Ateneo de Manila University Press.
12. **Schachter, P., & Otanes, F. T. (1972).** *Tagalog Reference Grammar.* University of California Press.
13. **Gonzalez, A. (1983).** When does an error become a feature of Philippine English? In R. B. Noss (Ed.), *Varieties of English in Southeast Asia* (pp. 150–172). SEAMEO RELC.
14. **Bautista, M. L. S. (2000).** *Defining Standard Philippine English: Its Status and Grammatical Features.* De La Salle University Press.
15. **Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004).** *The International Corpus of English – Philippines (ICE-PHI).* De La Salle University.
16. **Martin, I. P. (2014).** Philippine English revisited. *World Englishes*, 33(1), 50–59.
17. **Borlongan, A. M. (Ed.). (2022).** *Philippine English: Development, Structure, and Sociology of English in the Philippines.* Routledge.
18. **Biber, D., & Gray, B. (2010).** Challenging stereotypes about academic writing: Complexity, elaboration, explicitness. *Journal of English for Academic Purposes*, 9(1), 2–20.
19. **Hyland, K. (2005).** *Metadiscourse: Exploring Interaction in Writing.* Continuum.
20. **Mojica, L. A. (2005).** Filipino authors' ways of showing detachment/commitment in their English academic papers. *Linguistic Society of the Philippines*.
21. **Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019).** An analysis of move-strategy structure and functions of informality in Philippine English undergraduate theses.
22. **Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024).** Transitions and hedges: The preferred metadiscourse markers in research articles across English varieties and disciplines. *BRU ELT Journal*.
23. **Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024).** Dense and disconnected: Analyzing the sedimented style of ChatGPT-generated text at scale. *Written Communication*, 41(4).
24. **Paech et al. (ICLR 2026).** Antislop: A comprehensive framework for identifying and eliminating repetitive patterns in language models.
25. **Shaib et al. (COLM 2026).** Measuring AI 'slop' in text.
26. **Park, Jeong, & Kim (EMNLP 2026).** Empirical study on English editing and AI detector false positives against non-native academic writing.
