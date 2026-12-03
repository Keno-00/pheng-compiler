# `pheng-compiler`

`pheng-compiler` is a deterministic, pure-diagnostics **Standard Philippine English (PhEng)** prose compiler built for AI agents.

Instead of asking Filipino readers to maintain fragile custom instructions that steer models away from Western "AI prose" or Taglish overcorrections, an agent compiles its draft response through `pheng-compiler`, reads exact diagnostic codes and directives, and iterates until `exit_code == 0`. Grounded in World Englishes and Philippine English corpus research (Llamzon, 1969; Bautista, 2000; Bautista, Lising, & Dayag, 2004), the compiler never mutates prose directly and leaves all rewriting to the calling agent.

## Core Design Principles

1. **Pure Diagnostics and Gatekeeping**: Like `rustc` or `tsc`, `pheng-compiler` emits deterministic diagnostics, character and line/column spans, alignment scores (`0–100`), and pass/fail exit codes (`0` or `1`).
2. **Strictly Standard / Educated Philippine English**: The compiler enforces pure, educated English consistent with ICE-PHI norms, rejecting both generic Western LLM clichés and Tagalog code-switching.
3. **Contrastive Aspect and Information Structure**: Beyond surface style, the compiler checks verb temporal/aspectual sequences, evidential periphrasis, literal Tagalog-to-English calques, and topic-comment context fronting (Schachter & Otanes, 1972; Bautista, 2004).
4. **Zero Runtime Dependencies**: Core parsing, rule checking, CLI, and `stdio` MCP transport run strictly on the Python 3.12 standard library, with an optional `spaCy` backend seam.

## Quick Start

```bash
# Sync the project and dev tools
uv sync --group dev

# Check prose from stdin in JSON mode
echo "Thank you for your inquiry. We have already updated the records." | uv run pheng check --format json

# Check a Markdown file with strict formal gating
uv run pheng check draft.md --profile formal --strict

# Inspect the linguistic basis and directive for a specific rule
uv run pheng explain TENSE004

# List all 24 rules and their effective severities under a profile
uv run pheng rules --profile technical
```

## Rule Families and Context Profiles

`pheng-compiler` evaluates 24 rules across six families, while four context profiles (`general`, `formal`, `technical`, and `academic`) tune severity levels without altering rule logic.

| Family | Rules | Focus |
| --- | --- | --- |
| `AI` | `AI001`–`AI004` | Anti-AI-prose clichés, contrast cadence, US-aligned spelling, and em-dash density. |
| `PUR` | `PUR001`–`PUR003` | Pure-English guard against Tagalog particles, code-switching, and tropes. |
| `DISC` | `DISC001`–`DISC004` | Discourse framing, sentence cadence, paragraph signposting, and bullet synthesis. |
| `PRAG` | `PRAG001`–`PRAG004` | Courteous PhEng register, non-blunt directives, and contraction norms. |
| `LEX` | `LEX001`–`LEX004` | International clarity, Philippine unit/timezone context, and ICE-PHI whitelist. |
| `TENSE` | `TENSE001`–`TENSE005` | Aspectual anchoring, tense consistency, evidentials, calques, and topic fronting. |

In addition, each profile adapts strictness to the communicative setting: `general` balances everyday guidance, `formal` elevates contraction and grammatical checks for official correspondence, `technical` relaxes imperative openings and contractions for developer workflows, and `academic` enforces full scholarly poise.

## Documentation

| Document | Scope |
| --- | --- |
| [Linguistic Foundation](docs/linguistic-foundation.md) | Outer Circle rationale, ICE-PHI norms, and Filipino-to-PhEng morphosyntax. |
| [Rule Reference](docs/rule-reference.md) | Complete specification of all 24 rules, profile matrix, and ICE-PHI whitelist. |
| [Agent Integration Guide](docs/agent-integration.md) | Compile-fix loop, CLI schema, thin `stdio` MCP server, and Python API. |
| [References and Cross-Reference](docs/references.md) | Full annotated bibliography mapping linguistic works to compiler modules. |

## Python API and MCP Server

You can run the built-in JSON-RPC 2.0 MCP server (Model Context Protocol Specification, 2024–2025) over `stdio` via `uv run pheng serve-mcp` or `uv run pheng-mcp`, exposing `check_pheng`, `explain_rule`, and `list_rules`.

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
- Llamzon, T. A. (1969). *Standard Filipino English*. Ateneo de Manila University Press.
- Schachter, P., & Otanes, F. T. (1972). *Tagalog Reference Grammar*. University of California Press.

For the full bibliography and rule-family mapping, see [References and Cross-Reference](docs/references.md).
