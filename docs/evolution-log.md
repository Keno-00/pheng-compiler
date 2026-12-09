# `pheng-compiler` Version Evolution & External Writing Benchmark Log

This log tracks progressive compiler improvements across tagged versions using **frozen external benchmark texts**. Every release is evaluated against real Philippine human writing and archived raw LLM outputs, never self-generated test sentences.

## Frozen External Control & Redteam Suite

| ID | Source | Profile | Role |
| --- | --- | --- | --- |
| `EXT-01` | Verbatim Ma. Lourdes S. Bautista (*Asian Englishes*, ICE-PHI overview) | `academic` & `academic-intl` | Human PhEng scholarly control (must stay `100/100 PASS`) |
| `EXT-02` | Verbatim *Philippine Star* Editorial (*"Early learning crisis"*, Oct 29, 2026) | `general` | Human PhEng journalism control (must stay `100/100 PASS`) |
| `EXT-03` | Verbatim `.edu.ph` thesis excerpts (CPU / UP Diliman / DLSU) | `academic` vs `academic-intl` | Local vs. international thesis calibration |
| `EXT-04` | Archived raw Gemini Quantum Concept Paper (`tests/test_redteam_gemini.py`) | `academic` | Raw LLM hype, rhetorical questions, & lazy-patch stress test |
| `EXT-05` | Archived raw ChatGPT Manila Traffic + Remote Work (`tests/test_redteam_chatgpt.py`) | `general` | Clipped micro-paragraphs, bullet bloat, & trailing benefit-clause test |
| `EXT-06` | Verbatim PRNewswire AI marketing excerpt | `general` | RLHF buzzword density without multi-word `AI001` clichés |

---

## Version Summary Across Tagged Releases

| Version | Tag | Rules | Tests | Key Architectural Shift |
| --- | --- | --- | --- | --- |
| `0.5.0` | `v0.5.0` | 26 | 82 | Baseline zero-dep compiler, stylometry metrics, static voice rejuicer. |
| `0.6.0` | `v0.6.0` | 37 | 111 | +11 ICE-PHI/academic rules (`DISC006`, `PRAG005`, `LEX005`–`LEX009`, `TENSE006`–`TENSE008`, `ACAD005`), `.gov.ph` & `academic-intl` symmetry, `rewrite_scope` + `anti_shortcuts` rejuicer. |
| `0.7.0` | `v0.7.0` | 40 | 117 | Distributional stylometry (`AI005`: CV, opener entropy, RLHF buzzword density), diff-aware shallow-patch blocker (`AI006` + `CompileSession`), long-doc/session momentum decay (`DISC007`). |
| `0.8.0` | `v0.8.0` | 41 | 120 | Structural LLM trailing benefit-tail gate (`DISC008`: `while allowing...`, `, enabling...`, `so [teams] can [verb] faster`, `before deadlines slip`), spelled-out number & proper-noun syntax fixes, generalized `AI003` verb `analyses`. |
| `0.9.0` | `v0.9.0` | 42 | 123 | Corpus-calibrated zero-dependency PhEng-vs-AI statistical voice model (`voice_model.py` + `data/voice_weights.json`, reproducible via `scripts/calibrate_voice_model.py`) and `AI007` gating with auditable structural signals; verified `0%` false positives on held-out Filipino human prose. |
| `0.10.0` | `v0.10.0` | 42 | 128 | Voice Rejuicer nominal end-weight overhaul verified against both `strict=True` rules and the corpus `voice_model.py` (`p_ai < 0.35`, PhEng alignment `70–89/100` across all prose briefs); complete `v0.5.0`–`v0.10.0` documentation and external evolution audit. |
| `0.11.0` | `v0.11.0` | 42 | 134 | **Paced Cause-and-Effect Architecture** (Markey et al., 2024; Hyland, 2005; Gamad et al., 2024): AST-backed bare clausal purpose `so` detection in `DISC006`, long-sentence `, which <consequence verb>` detection in `DISC008`, recalibrated `voice_model.py` rewarding paced `Consequently,`/`Thus,`/`Therefore,` splits, `TENSE005` fronted-signpost fix (`However, because...`), and verified bibliographic citations across all rules. |
| `0.12.0` | `v0.12.0` | 43 | 141 | **DepEd-to-Acrolect Philippine English Foundation** (DepEd K-12/MATATAG Grades 1–10 & SHS *Reading and Writing Skills*; Halliday & Hasan, 1976; Biber & Gray, 2010; Martin, 2014): new `DISC009` flagging stacked hyphenated pre-modifiers, parenthetical cargo-dumps, and overloaded enumeration tails across all prose profiles; `nominal_compression_per_100` added to `voice_model.py` (`+0.326` weight, `0%` held-out human FP); DepEd unity/cohesion embedded across all 6 register briefs; fixed `ACAD004` epistemic `suggest` and `syntax.py` `-tions`/participial-adjective tagging. |
| `0.13.0` | `v0.13.0` | 43 | 152 | **DepEd Core Data Model & AST Primitives**: Added `DepEdPillar`, `JoosSpeechStyle`, `DevelopmentPattern`, `DepEdRubricReport`, and mandatory `deped_competency`/`deped_goal` metadata across all rules; upgraded `syntax.py` verbal disambiguation + sentence primitives (`sentence_class`, `subject_verb_distance`, `opening_transition_role`, `has_comma_splice`); added `discourse_ast.py`; refactored `TENSE001` (protecting clean timeless present exposition) and `DISC003` (transition-role discipline). |
| `0.14.0` | `v0.14.0` | 51 | 162 | **Full DepEd Curriculum Rule Expansion**: Added `ORG001`, `COH001`, `LANG001`, `MECH001`–`MECH005` covering paragraph unity, demonstrative reference, fact/opinion/assertion, comma splices/fragments, SVA, dangling modifiers/S-V distance, parallelism (plus `AI004` DepEd parallelism guard), and first-mention acronyms. |
| `0.15.0` | `v0.15.0` | 51 | 165 | **Positive-Weighted DepEd Voice Model & SHS Bound Thesis Corpus**: Expanded `voice_model.py` to 20 features (+5 positive DepEd signals: `lexical_reiteration_ratio`, `mean_sv_clarity`, `transition_role_diversity`, `clause_structure_balance`, `clean_enumeration_ratio`) calibrated on 20 Philippine human/SHS Practical Research/PSHS/DepEd passages vs. 20 raw LLM outputs (`0%` FP across 10 strictly held-out controls, mean alignment `81.4/100`). |
| `0.16.0` | `v0.16.0` | 51 | 171 | **Holistic Agent Embodiment**: Rewrote all 6 `RegisterBrief` `exemplar_good` passages (`100/100` strict + `80–88/100` prose alignment); added `blueprints.py` (8 Patterns of Development + 7 Genres including `shs_bound_thesis` Chapters 1–5); pillar-grouped `rejuicer.py`; expanded `AI006` to `DISC006`/`DISC009` + per-pillar `CompileSession` telemetry; added MCP Prompts + `get_writing_blueprint` + `get_curriculum_map`; added `pheng export-prompt` & `skills/deped-pheng-writer/SKILL.md`. |
| `1.0.0` | `v1.0.0` | 51 | 173 | **Curriculum Evaluation Harness & RLVR Reward API**: Added `evaluator.py` (`pheng eval` Report Card & `evaluate_for_training()` 0.0–1.0 reward API for SFT/DPO/GRPO), verified `100.0%` pass / `0.0%` FP across human & SHS bound thesis controls (`mean_human_reward=0.950` vs. `mean_llm_reward=0.387`), and synchronized all documentation. |

---

## Writing Evolution Snapshots (External Before → Progressive Revisions)

### Benchmark A: Archived Gemini Opening (`EXT-04`, `academic`, strict)
- **Raw External Before (Gemini):**
  > I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional grayscale demos and forces it to answer a harder engineering question: can a quantum representation of three-dimensional, multi-channel volumetric data actually earn its keep?
- **`v0.5.0` behavior:** Caught `AI001` (`earn its keep`), missed the body rhetorical question `?`, and suggested Mad-Libs swap `justify its cost` (allowing `"can justify its circuit overhead"` or `"carry its own weight"` to pass `100/100`).
- **`v0.6.0` behavior:** Caught `AI001` + `ACAD002` (rhetorical question) and emitted `scope=rewrite_sentence` + `anti_shortcuts` forbidding Mad-Libs synonym swapping.
- **`v0.7.0` behavior:** Enforced `AI006` in `CompileSession` / MCP / `--prev-draft` — a lazy Rottweiler swap (`earn its keep` → `carry its own weight`) failed with **90% skeleton overlap**, forcing a genuine Standard PhEng rewrite:
  > This proposed thesis evaluates the circuit overhead, gate depth, and empirical trade-offs of representing three-dimensional, multi-channel volumetric data on multi-level qudits. *(100/100 PASS)*

### Benchmark B: Verbatim PRNewswire AI Pitch (`EXT-06`, `general`, strict)
- **Raw External Before:**
  > The platform analyses real-time industry trending topics using AI to instantaneously surface the most compelling story angles for brands, augmenting intuition with actionable data and driving a robust, holistic campaign strategy. Using generative AI, Create+ instantly generates videos, blog posts, and personalized media pitches in a seamless workspace so teams can leverage transformative workflows.
- **`v0.5.0` / `v0.6.0` behavior:** Zero `AI001` hits (no multi-word clichés matched).
- **`v0.7.0` behavior:** Caught **`AI005`** (*5 RLHF buzzwords, 9.09 per 100 words: `holistic`, `leverage`, `robust`, `seamless`, `transformative`*).
- **Known `v0.7.0` gap resolved in `v0.8.0`:** In `v0.7.0`, an AI rewrite (`"...so communications teams can publish faster"` and `"...while allowing engineers to surface blockers before deadlines slip"`) passed `100/100` despite obvious LLM trailing benefit clauses, and `The platform analyses` missed `AI003`.
- **`v0.8.0` behavior:** Catches `AI003` (`The platform analyses`), `AI005` (5 RLHF buzzwords), and **`DISC008`** (trailing participial & `so [teams] can [verb]` tails + `before deadlines slip`), driving genuine nominal end-weight rewrites:
  - *PRNewswire (`v0.8.0` nominal end-weight, `100/100 PASS`):*
    > The platform analyzes current industry news to identify relevant story angles from live topic data. From a single press release, Create+ drafts videos, articles, and targeted media pitches in one shared workspace for faster publication.
  - *Remote work (`v0.8.0` nominal end-weight, `100/100 PASS`):*
    > When distributed teams cannot rely on hallway conversations, clear written updates prevent misunderstandings and reduce duplicate work. Regular check-ins also build trust across time zones and give engineers a direct channel for early issue reports ahead of project deadlines.

### External Human Controls (`EXT-01`, `EXT-02`, `EXT-03`) & Held-Out `v0.9.0` Voice Alignment
- `EXT-01` (Bautista verbatim): **`100/100 PASS`** (`v0.9.0` `p_ai = 0.176`, **PhEng alignment `82/100`**).
- `EXT-02` (*Philippine Star* editorial, held-out): **`100/100 PASS`** (`v0.9.0` `p_ai = 0.088`, **PhEng alignment `91/100`**).
- UP Diliman Foodscapes Abstract (2025, held-out): **`p_ai = 0.094`**, **PhEng alignment `91/100`** (`0` `AI007` false positives).
- `EXT-03` (`.edu.ph` thesis snippets): **`97/100`** in `academic` (only `LEX003` `utilized`), cleanly separating `ACAD003` local markers in `academic-intl`.
- `EXT-04` (Gemini Concept Paper raw vs. revised): `p_ai` drops from **`0.662`** (`alignment 34/100`) on raw Gemini to **`0.360`** (`alignment 64/100`) on clean PhEng.
- `EXT-06` (PRNewswire AI pitch raw vs. nominal end-weight PhEng): `p_ai` drops from **`0.752`** (`AI007` triggered) to **`<= 0.35`** (`100/100 PASS`).

### Register Brief Self-Hosting & Corpus Voice Alignment (`v0.10.0`)
Every prose `RegisterBrief` across `general`, `formal`, `technical`, `academic`, and `academic-intl` now passes **100/100** under `strict=True`. Each brief also scores strongly as **Human PhEng** (`p_ai < 0.35`) on `voice_model.py`. As a result, the Voice Rejuicer itself models concrete nominal end-weight across all five registers.

### Benchmark C: Academic Pseudo-Paper Bare Purpose `so` & Unpaced Consequence Tails (`v0.11.0`)
- **Before (`v0.10.0` gap caught during live academic drafting):**
  > Under this architecture, peer-reviewed Philippine linguistic norms override automated AI-slop heuristics so legitimate formal frame markers remain protected from false positives.
- **`v0.10.0` behavior:** Passed `100/100` in `academic-intl` because `DISC006` only checked `, so` / `So,` and missed bare clausal purpose `so <NP> <verb>`; meanwhile `TENSE005` falsely flagged `"However, because..."` because `"However,"` split off as a verbless leading clause.
- **`v0.11.0` behavior:** `DISC006` catches bare clausal purpose `so` via AST verb-chain verification, `DISC008` catches long-sentence `, which allows/enables/ensures...` consequence tack-ons, `TENSE005` honors fronted discourse signposts before `because`, and `voice_model.py` + `rejuicer.py` reward paced explicit consequence sentences:
  > Under this architecture, peer-reviewed Philippine linguistic norms override automated AI-slop heuristics. Consequently, legitimate formal frame markers remain protected from false positives. *(100/100 PASS; lower `p_ai`)*

### Benchmark D: DepEd Sentence Unity, Unpacked Pre-Modifiers & Clean Enumerations (`v0.12.0`)
- **Before (`v0.11.0` gap — passed `100/100` yet felt heavy to Filipino readers):**
  > To govern register variation, the compiler defines six profiles (general, formal, technical, terse, academic, and academic-intl). The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD, and every rule in the registry must declare a published source.
- **`v0.12.0` behavior:** `DISC009` flags both the parenthetical 6-item cargo-dump and the extra clause forced onto the end of the enumeration sentence, while `voice_model.py` penalizes stacked hyphenated pre-modifiers (`nominal_compression_per_100` weight `+0.326`), guiding writers to DepEd sentence unity and explicit lexical reiteration:
  > To govern register variation, the compiler defines six profiles. The six profiles are general, formal, technical, terse, academic, and academic-intl. The seven families are AI, PUR, DISC, PRAG, LEX, TENSE, and ACAD. Every rule in the registry must declare a published source. *(100/100 PASS; `nominal_compression_per_100 = 0.0`)*

### Safe Rollback Points
- **`v0.5.0`** (`8c9c236`): Original baseline before overnight progression.
- **`v0.6.0`** (`a0e8506`): 37 ICE-PHI/academic rules + rewrite-scope rejuicer (prior to statistical/session layers).
- **`v0.8.0`** (`e036806`): Structural trailing benefit-tail gate (`DISC008`) + syntax/AI003 fixes.
- **`v0.9.0`** (`c1f90b3`): Corpus-calibrated PhEng-vs-AI statistical voice model (`AI007`).
- **`v0.10.0`** (`7c61980`): Rejuicer nominal end-weight alignment + full documentation & verified test suite.
- **`v0.11.0`** (`e339485`): Research-backed Paced Cause-and-Effect (`DISC006` bare clausal `so`, `DISC008` `, which` consequence tails, `TENSE005` fronted-signpost fix, verified Markey et al., 2024 + Hyland, 2005 citations).
- **`v0.12.0`** (`7ac6275`): DepEd K-12/MATATAG & SHS *Reading and Writing Skills* foundation (`DISC009`, `nominal_compression_per_100`).
- **`v0.13.0`** (`905d4d9`): DepEd 4-pillar core data model, `discourse_ast.py`, verbal disambiguation, `TENSE001`/`DISC003` refactor.
- **`v0.14.0`** (`415b130`): Full DepEd curriculum rule expansion (`ORG001`, `COH001`, `LANG001`, `MECH001`–`MECH005`).
- **`v0.15.0`** (`c6db50f`): 20-feature positive-weighted DepEd `voice_model.py` calibrated on Philippine & SHS Practical Research / PSHS bound thesis corpora.
- **`v0.16.0`** (`84df133`): Holistic agent embodiment (`blueprints.py`, rewritten exemplars, MCP prompts/tools, `pheng export-prompt`, `skills/deped-pheng-writer/SKILL.md`).
- **`v1.0.0`**: Curriculum evaluation harness (`pheng eval`), deterministic RLVR reward API (`evaluate_for_training`), and full docs sync.
