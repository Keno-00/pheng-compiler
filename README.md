# `pheng-compiler`

`pheng-compiler` is a deterministic, pure-diagnostics **Standard Philippine English (PhEng)** prose compiler built for AI agents.

Instead of asking Filipino readers to maintain fragile custom instructions that steer models away from Western "AI prose" or Taglish overcorrections, an agent compiles its draft response through `pheng-compiler`, reads exact diagnostic codes and directives, and iterates until `exit_code == 0`. Grounded in World Englishes, Philippine academic linguistics, and empirical 2025–2026 AI-slop research (Llamzon, 1969; Bautista, 2000; Bautista, Lising, & Dayag, 2004; Paech et al., 2026; Shaib et al., 2026), the compiler enforces a strict citation contract across every rule.

## Core Design Principles

1. **Pure Diagnostics and Gatekeeping**: Like `rustc` or `tsc`, `pheng-compiler` emits deterministic diagnostics, character and line/column spans, alignment scores (`0–100`), and pass/fail exit codes (`0` or `1`).
2. **Research-Backed Contract and PhEng Precedence**: `RuleRegistry.register()` already rejects any rule without verified citations, while peer-reviewed Philippine English findings continue to override AI-slop heuristics (`PhEng > AI-Slop`).
3. **Contrastive Aspect and Academic Stance**: Beyond surface style, the compiler checks verb temporal/aspectual sequences, evidential periphrasis, literal Tagalog-to-English calques, topic-comment fronting, and Philippine thesis versus international journal conventions (Schachter & Otanes, 1972; Mojica, 2005; Gamad et al., 2024).
4. **Zero Runtime Dependencies**: Core parsing, quantitative stylometry, rule checking, CLI, and `stdio` MCP transport run strictly on the Python 3.12 standard library, with an optional `spaCy` backend seam.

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

# List all 43 rules and their effective severities under a profile
uv run pheng rules --profile technical
```

## Rule Families and Context Profiles

`pheng-compiler` evaluates 43 strictly cited rules across seven families, while six context profiles (`general`, `formal`, `technical`, `terse`, `academic`, and `academic-intl`) tune severity levels without altering rule logic.

| Family | Rules | Focus |
| --- | --- | --- |
| `AI` | `AI001`–`AI007` | Anti-AI-prose clichés, phantom foils, US-aligned spelling, structural & distributional stylometry (`CV`/entropy/RLHF density), diff-aware shallow-patch blocking (`AI006`), and corpus-calibrated statistical PhEng-vs-AI voice drift (`AI007`). |
| `PUR` | `PUR001`–`PUR003` | Pure-English guard against Tagalog particles, code-switching, and tropes. |
| `DISC` | `DISC001`, `DISC003`–`DISC009` | Discourse framing, signposting, AI bullet synthesis, paratactic cohesion, formal resultatives & bare purpose `so` (`DISC006`), long-document momentum decay (`DISC007`), compressed trailing payoff clauses (`DISC008`), and DepEd unpacked sentence unity / nominal compression (`DISC009`). |
| `PRAG` | `PRAG001`, `PRAG003`–`PRAG005` | Courteous directives, contraction norms, formal correspondence closings, and politeness economy. |
| `LEX` | `LEX002`–`LEX009` | Philippine PHT/metric standards, crisp wording, ICE-PHI grammar, mass nouns, prepositions, complements, and partitives. |
| `TENSE` | `TENSE001`–`TENSE008` | Aspectual anchoring, tense consistency, evidentials, calques, topic fronting, perfect-past anchoring, modal `would`, and enclitic adverb transfer. |
| `ACAD` | `ACAD001`–`ACAD005` | Academic stance hedging, Gustilo/Hyland informality guard, local thesis usage, mandative subjunctive, and international lexical false friends. |

In addition, each profile adapts strictness to the communicative setting. Currently, `general` balances everyday guidance, `formal` enables `PRAG004` closings and stricter grammar for official correspondence, `technical` relaxes imperative openings and contractions, and `terse` disables paragraph-length rules for presentation slides, UI microcopy, and graphic labels. Meanwhile, `academic` honors documented Philippine thesis norms (such as `wherein` and `the researcher`), whereas `academic-intl` filters those localized forms for international peer-reviewed journals.

## Documentation

| Document | Scope |
| --- | --- |
| [Linguistic Foundation](docs/linguistic-foundation.md) | Outer Circle rationale, PhEng precedence, ICE-PHI norms, and academic stance. |
| [Rule Reference](docs/rule-reference.md) | Complete specification of all 43 cited rules, six-profile matrix, and whitelist. |
| [Evolution Log](docs/evolution-log.md) | Cross-version writing progression (`v0.5.0`–`v0.12.0`) against frozen external Philippine human and raw LLM benchmarks. |
| [Agent Integration Guide](docs/agent-integration.md) | Compile-fix loop, CLI schema, thin `stdio` MCP server, and Python API. |
| [References and Cross-Reference](docs/references.md) | Annotated bibliography mapping linguistic, statutory, and 2025–2026 AI-slop sources. |

## Python API and MCP Server

You can run the built-in JSON-RPC 2.0 MCP server (Model Context Protocol Specification, 2024–2025) over `stdio` via `uv run pheng serve-mcp` or `uv run pheng-mcp`, exposing `check_pheng`, `explain_rule`, `list_rules`, and `get_register_brief`.

```python
from pheng_compiler import compile_text

result = compile_text(
    "Because the audit window closes tomorrow, we have already prepared the endorsement memo.",
    profile="formal",
    strict=True,
)
assert result.passed
```

## Selected References

- Bautista, M. L. S. (2000). *Defining Standard Philippine English: Its Status and Grammatical Features*. De La Salle University Press.
- Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004). *The International Corpus of English – Philippines (ICE-PHI)*. De La Salle University.
- Borlongan, A. M. (Ed.). (2022). *Philippine English: Development, Structure, and Sociology of English in the Philippines*. Routledge.
- Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024). Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines. *BRU ELT Journal*.
- Mojica, L. A. (2005). *Filipino authors' ways of showing detachment/commitment in their English academic papers*. Linguistic Society of the Philippines.
- Paech et al. (2026). *Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models*. ICLR 2026.

For the full bibliography and rule-family mapping, see [References and Cross-Reference](docs/references.md).
