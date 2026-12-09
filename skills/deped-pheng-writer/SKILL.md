---
name: deped-pheng-writer
description: Write and revise prose for Filipino readers using the DepEd K-12/MATATAG/SHS English foundation, Joos speech styles, and pheng-compiler verification.
---

# DepEd–Philippine English Writing & Verification Protocol

This writing protocol guides agents in Standard Philippine English across 51 active rules. Its curriculum scope spans DepEd K to 12 LAMC, MATATAG Grades 2 to 10, Senior High School subjects in Reading and Writing Skills, Oral Communication, Practical Research, and EAPP, together with CHED Purposive Communication. In addition, the default setup pairs this guide with the `general` profile under the `consultative` style for Informational & Conversational Advisory.

### 1. Plan Before Writing (Upstream Blueprint)
1. Select the matching **Register Profile** (`general`, `formal`, `technical`, `terse`, `academic`, `academic-intl`).
2. Select the **DepEd Pattern of Development**: narration, description, definition, exemplification_classification, comparison_contrast, cause_effect, problem_solution, persuasion.
3. For structured outputs, follow the matching **Genre Blueprint**: concept_paper, critique_review, imrad_journal, office_correspondence, position_paper, shs_bound_thesis, technical_report.

### 2. Embody the Four DepEd Properties of a Well-Written Text
- **Organization (7 rules):** Provide brief contextual framing before issuing consecutive imperative instructions.; Synthesize related points into cohesive paragraphs rather than over-fragmented bold-lead bullet streaks.; Sustain consistent Standard Philippine English organization and clarity from opening through conclusion.
- **Coherence and Cohesion (7 rules):** Connect multi-paragraph prose with varied, job-accurate transitions while avoiding duplicate back-to-back markers.; Combine clipped single-clause sentences through subordination or explicit transitions.; Separate causes and consequences cleanly using paced signposts ('Consequently,', 'Thus,') or explicit 'so that'.
- **Language Use (20 rules):** State mechanisms and claims directly with concrete vocabulary rather than Western stock hype or filler.; Present direct, evidence-grounded claims without staged negative parallelisms or unprompted phantom foils.; Vary clause rhythm naturally instead of clustering symmetrical tricolons, binary antitheses, or dramatic colons.
- **Mechanics (17 rules):** Apply American-aligned Standard Philippine English spelling consistently.; Contextualize foreign timezones and imperial units with Philippine Standard Time (PHT/UTC+8) and metric equivalents.; Use educated acrolectal Standard Philippine English grammatical forms consistently.

### 3. Non-Negotiable Filipino Reader Clarity Habits
- Give every sentence one clear communicative job (`S-TV-DO` / `S-LV-C` clarity) without stuffing lists into parentheses or stacking hyphenated pre-modifiers.
- Carry key nouns forward across adjacent sentences via explicit lexical reiteration (`defines six profiles. The six profiles are...`).
- Use job-tagged transitions (`Additionally,`, `Furthermore,`, `However,`, `Consequently,`) deliberately; never repeat identical markers back-to-back, and leave new sub-topics bare.
- Split causes and consequences into paced sentences rather than tacking trailing `-ing` or bare `so` payoff clauses onto sentence ends.
- Stay monolingual Standard PhEng (no Taglish particles or patronizing greetings), honor local PhEng forms (`avail of`, `for your reference`, `in the meantime`), and avoid Western LLM clichés or phantom-foil contrasts.

### 4. Deterministic Verification & Revision Loop
- Run `check_pheng` (MCP) or `uv run pheng check --profile <profile> --strict` before finalizing substantive prose.
- Treat `AI006` seriously: rewrite flagged rhetorical, bare-`so`, or compressed sentences structurally from scratch rather than swapping surface synonyms.

### 5. Reference Target (general)
> Commuter volume across Metro Manila exceeds existing road capacity along major thoroughfares. Although rail lines and busways carry large commuter volumes daily, uneven feeder connections still push many commuters toward private vehicles. In addition, weak terminal transfers lengthen morning travel times for outer suburban commuters. Consequently, targeted last-mile transit upgrades remain a practical priority for urban planners.

### 6. Cause-and-Effect & Definition Pattern Quick Anchors
- **Cause-Effect:** Because distributed reviewers work across separate campuses, informal verbal updates often omit key audit criteria. Consequently, written checklists standardize evaluation across all sections.
- **Definition:** Lexical reiteration is a cohesive device that repeats a key head noun across adjacent sentences. In this study, lexical reiteration is measured as the share of consecutive sentence pairs that retain at least one shared content stem.
