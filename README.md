# `pheng-compiler`

`pheng-compiler` (`v1.0.0`) is a deterministic, zero-dependency **DepEd–Philippine English (Standard/Educated PhEng)** prose compiler, holistic writing blueprint engine, and RLVR evaluation suite built for AI agents.

`pheng-compiler` places **Philippine English education** at the center of both deterministic compilation and upstream AI agent drafting. Specifically, the compiler draws its norms from the DepEd **K to 12 LAMC**, **MATATAG** for Grades 2–10, and **CHED *Purposive Communication***. Its Senior High School foundation spans four core and applied subjects: *Reading and Writing Skills*, *Oral Communication in Context*, *Practical Research 1 & 2*, and *EAPP*. Consequently, every DepEd topic operates simultaneously as an empirical compiler rule and as a positive model goal.

## Core Design Principles

1. **Four DepEd Pillars + Dual Holistic Scoring**: Every rule maps to DepEd's *Four Properties of a Well-Written Text* (`organization`, `coherence_cohesion`, `language_use`, `mechanics`) alongside legacy rule families, emitting deterministic spans, exit codes (`0`/`1`), and a positive `DepEdRubricReport`.
2. **Upstream Cognitive Blueprints & Portable Skill**: `blueprints.py` models all 8 DepEd *Patterns of Development*, Martin Joos's *Five Speech Styles*, and 7 *SHS/EAPP/Institutional Genres* (including full 5-chapter `shs_bound_thesis` manuscripts), exported directly via `pheng export-prompt` and `skills/deped-pheng-writer/SKILL.md`.
3. **Corpus-Calibrated Against Philippine & SHS Bound Thesis Corpora**: The 20-feature statistical `voice_model.py` balances AI-slop signals with 5 positive DepEd structural features (`lexical_reiteration_ratio`, `mean_sv_clarity`, `transition_role_diversity`, `clause_structure_balance`, `clean_enumeration_ratio`), calibrated on 20 Philippine human/SHS/PSHS/DepEd passages vs. 20 LLM outputs (`0%` FP across 10 held-out human controls).
4. **Zero Runtime Dependencies + RLVR Ready**: Core parsing, `discourse_ast.py`, stylometry, CLI, MCP server (`tools` + `prompts`), and `evaluate_for_training()` run strictly on Python 3.12+ stdlib (`spaCy` optional).

## Quick Start

```bash
# Sync the project and dev tools
uv sync --group dev

# Check prose from stdin in JSON mode
echo "Thank you for your inquiry. We have already updated the records." | uv run pheng check --format json

# Check a Philippine thesis draft versus an international journal submission
uv run pheng check thesis.md --profile academic --strict
uv run pheng check paper.md --profile academic-intl --strict

# Inspect the linguistic basis, evidence tier, and citations for a rule
uv run pheng explain ACAD001

# Load the positive Standard PhEng voice rejuicer brief for a register profile
uv run pheng brief --profile academic

# List all 51 rules filtered by profile or DepEd pillar
uv run pheng rules --profile technical --pillar mechanics

# Export synchronized agent prompts or portable skills
uv run pheng export-prompt --target system --profile general

# Run the built-in DepEd KS1-4 & SHS bound thesis curriculum benchmark
uv run pheng eval --format human
```

## DepEd Pillars, Rule Families, and Context Profiles

`pheng-compiler` evaluates **51 strictly cited rules** indexed by DepEd's **Four Properties of a Well-Written Text** (`organization`, `coherence_cohesion`, `language_use`, `mechanics`). The rule registry also preserves eleven legacy and curriculum groups: `AI`, `PUR`, `DISC`, `PRAG`, `LEX`, `TENSE`, `ACAD`, `ORG`, `COH`, `LANG`, and `MECH`. Six context profiles tune rule severities without mutating the source text, anchored to **Martin Joos's Speech Styles**: `general` (Consultative), `formal` (Formal), `technical` (Consultative), `terse` (Frozen), `academic` (Formal SHS or University Thesis), and `academic-intl` (Formal International Journal).

| DepEd Pillar / Family | Rules | Focus |
| --- | --- | --- |
| `AI` | `AI001`–`AI007` | Anti-AI-prose clichés, phantom foils, US-aligned spelling, structural & distributional stylometry (`CV`/entropy/RLHF density), anti-shallow-patch blocking (`AI006`), and 20-feature PhEng-vs-AI voice drift (`AI007`). |
| `PUR` | `PUR001`–`PUR003` | Pure-English guard against Tagalog particles, code-switching, and tropes. |
| `DISC` | `DISC001`, `DISC003`–`DISC009` | Contextual framing, transition-role discipline, bullet synthesis, paratactic cohesion, formal/bare `so` (`DISC006`), momentum decay (`DISC007`), trailing payoff tails (`DISC008`), and DepEd unpacked sentence unity (`DISC009`). |
| `PRAG` | `PRAG001`, `PRAG003`–`PRAG005` | Courteous directives, contraction norms, formal closings, and politeness economy. |
| `LEX` | `LEX002`–`LEX009` | Philippine PHT/metric standards, crisp wording, ICE-PHI grammar, mass nouns, prepositions, complements, and partitives. |
| `TENSE` | `TENSE001`–`TENSE008` | Past/state-change aspectual anchoring, tense consistency, evidentials, calques, topic fronting, perfect-past anchoring, modal `would`, and enclitic adverb transfer. |
| `ACAD` | `ACAD001`–`ACAD005` | Academic stance hedging, Gustilo/Hyland informality guard, local thesis usage, mandative subjunctive, and international lexical false friends. |
| **DepEd Curriculum Expansion** | `ORG001`, `COH001`, `LANG001`, `MECH001`–`MECH005` | Paragraph unity (`ORG001`), unattended demonstrative reference (`COH001`), fact/opinion/assertion calibration (`LANG001`), comma splices & fragments (`MECH001`), SVA (`MECH002`), dangling participles & S-V distance (`MECH003`), parallelism (`MECH004`), and acronym introduction (`MECH005`). |

In addition, each profile adapts strictness to the communicative setting. Currently, `general` balances everyday guidance, `formal` enables `PRAG004` closings and stricter grammar for official correspondence, `technical` relaxes imperative openings and contractions, and `terse` disables paragraph-length rules for presentation slides, UI microcopy, and graphic labels. Meanwhile, `academic` honors documented Philippine thesis norms (such as `wherein` and `the researcher`), whereas `academic-intl` filters those localized forms for international peer-reviewed journals.

## Documentation

| Document | Scope |
| --- | --- |
| [DepEd–PhEng Master Blueprint](docs/deped-pheng-blueprint.md) | Full DepEd K-12/MATATAG/SHS curriculum study, topic-to-rule matrix, and 4-layer architecture. |
| [Linguistic Foundation](docs/linguistic-foundation.md) | DepEd-first foundation, Outer Circle rationale, PhEng precedence, ICE-PHI norms, and academic stance. |
| [Rule Reference](docs/rule-reference.md) | Complete specification of all 51 cited rules, 4 DepEd pillars, six-profile matrix, and whitelist. |
| [Evolution Log](docs/evolution-log.md) | Cross-version writing progression (`v0.5.0`–`v1.0.0`) against external Philippine human, SHS thesis, and LLM benchmarks. |
| [Agent Integration Guide](docs/agent-integration.md) | Compile-fix loop, CLI schema, MCP tools/prompts, portable skill, and RLVR `evaluate_for_training()` API. |
| [References and Cross-Reference](docs/references.md) | Annotated bibliography mapping DepEd/CHED, linguistic, statutory, and 2025–2026 AI-slop sources. |

## Python API, MCP Server, and RLVR Evaluation

You can run the built-in JSON-RPC 2.0 MCP server (Model Context Protocol Specification, 2024–2025) over `stdio` via `uv run pheng serve-mcp` or `uv run pheng-mcp`. This MCP server exposes six tools: `check_pheng`, `explain_rule`, `list_rules`, `get_register_brief`, `get_writing_blueprint`, and `get_curriculum_map`. It also registers two native prompts, namely `deped_pheng_drafting_protocol` and `deped_pheng_holistic_revision`. For SFT/DPO/GRPO pipelines, `evaluate_for_training()` returns a deterministic `RewardBreakdown` (`0.0–1.0`).

```python
from pheng_compiler import compile_text, evaluate_for_training

result = compile_text(
    "Because the audit window closes tomorrow, we have already prepared the endorsement memo.",
    profile="formal",
    strict=True,
)
assert result.passed

reward = evaluate_for_training(
    "Because the audit window closes tomorrow, we have already prepared the endorsement memo.",
    profile="formal",
)
assert reward.total_reward >= 0.70
```

## Selected References

- Bautista, M. L. S. (2000). *Defining Standard Philippine English: Its Status and Grammatical Features*. De La Salle University Press.
- Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). *The International Corpus of English – Philippines (ICE-PHI)*. De La Salle University.
- Borlongan, A. M. (Ed.). (2022). *Philippine English: Development, Structure, and Sociology of English in the Philippines*. Routledge.
- Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. *BRU ELT Journal*.
- Mojica, L. A. (2005). *Filipino authors' ways of showing detachment/commitment in their English academic papers*. Linguistic Society of the Philippines.
- Paech et al. (2026). *Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models*. ICLR 2026.

For the full bibliography and rule-family mapping, see [References and Cross-Reference](docs/references.md).
