# Agent Integration Guide

`pheng-compiler` is designed as a deterministic gatekeeper for AI agents, similar in spirit to `rustc` or `tsc`. Rather than mutating prose automatically, the compiler evaluates an agent's draft, emits structured diagnostics with exact character and line/column spans, and lets the agent rewrite its response until `exit_code == 0`.

## Deterministic Compile-Fix Loop

In a typical workflow, an AI assistant prepares a candidate Markdown or plain-text response and passes it to `pheng check` (via CLI or MCP). Whenever `passed` is `false`, the agent reads each diagnostic's `code`, `span`, `directive`, and `suggestions` before revising the draft with code blocks and URLs left intact. Finally, the agent re-runs the compiler until `error_count` reaches `0`.

## Command-Line Interface (`pheng`)

The package exposes the `pheng` entrypoint with seven subcommands: `check`, `explain`, `rules`, `brief`, `export-prompt`, `eval`, and `serve-mcp`.

```bash
# Check prose from stdin in JSON mode with strict warning promotion
echo "Draft response text." | uv run pheng check --profile general --strict --format json

# Check a Markdown file and disable specific rules
uv run pheng check draft.md --profile formal --disable PRAG004,LEX002

# Inspect linguistic rationale and directives for a single rule
uv run pheng explain TENSE004 --format human

# Load the positive Standard PhEng voice rejuicer brief before drafting
uv run pheng brief --profile academic --format human

# List all 51 rules filtered by profile or DepEd pillar
uv run pheng rules --profile academic --pillar mechanics --format json

# Export synchronized DepEd-PhEng agent prompts or portable skill files
uv run pheng export-prompt --target system --profile general
uv run pheng export-prompt --target skill --profile general > skills/deped-pheng-writer/SKILL.md

# Run the DepEd KS1-4 & SHS bound thesis curriculum benchmark report card
uv run pheng eval --format human
```

### CLI Options and Exit Codes

| Flag / Code | Subcommand | Purpose |
| --- | --- | --- |
| `file` | `check` | File path or `-` to read from `stdin` (default `-`). |
| `--profile` | `check`, `rules`, `brief` | Selects `general`, `formal`, `technical`, `terse`, `academic`, or `academic-intl`. |
| `--strict` | `check` | Promotes `warning` diagnostics to `error` for strict gating. |
| `--format` | `check`, `explain`, `rules`, `brief` | Outputs `human` text or structured `json`. |
| `--disable` | `check` | Comma-separated rule codes to skip (repeatable). |
| `--backend` | `check` | Selects `builtin` (zero-dependency) or `spacy` syntax analyzer. |
| `--prev-draft` | `check` | Optional path to a prior failed draft to enforce diff-aware `AI006` shallow-patch detection. |
| Exit `0` | All | Compilation passed (`error_count == 0`). |
| Exit `1` | `check` | Compilation failed (`error_count > 0`). |
| Exit `2` | All | Invalid CLI argument, missing file, or unavailable backend. |

### JSON Output Schema

```json
{
  "passed": false,
  "exit_code": 1,
  "profile": "general",
  "strict": false,
  "score": {
    "overall": 86,
    "by_family": {
      "AI": 78,
      "PUR": 56,
      "DISC": 100,
      "PRAG": 100,
      "LEX": 100,
      "TENSE": 100,
      "ACAD": 100
    },
    "error_count": 3,
    "warning_count": 0,
    "info_count": 0
  },
  "diagnostics": [
    {
      "code": "PUR001",
      "family": "PUR",
      "severity": "error",
      "rule_title": "Tagalog Discourse Particle in Pure PhEng",
      "message": "Tagalog discourse particle 'po' violates Strictly Standard English register.",
      "matched_text": "po",
      "span": {
        "start": 33,
        "end": 35,
        "line": 1,
        "col": 34,
        "end_line": 1,
        "end_col": 36,
        "excerpt": "po"
      },
      "directive": "Remove the Tagalog discourse particle and express its pragmatic nuance using Standard Philippine English periphrasis.",
      "suggestions": ["kindly", "please"]
    }
  ],
  "stats": {
    "blocks": 1,
    "sentences": 1,
    "words": 7,
    "paragraphs": 1,
    "list_items": 0,
    "headings": 0,
    "stylometry": {
      "tricolon_count": 0,
      "tricolon_per_100_words": 0.0,
      "antithesis_count": 0,
      "dramatic_colon_count": 0,
      "sentence_length_cv": 0.0,
      "opener_entropy": 1.0,
      "body_word_count": 7,
      "body_paragraph_count": 1
    }
  },
  "voice_rejuicer": {
    "profile": "general",
    "rewrite_scope": "local_edit",
    "information_order": "Consequential Context (only when a real condition, constraint, or cause changes the claim) -> Direct Claim -> Concrete Detail...",
    "exemplar_good": "Commuter volume across Metro Manila continues to exceed existing road capacity...",
    "targeted_tips": [
      "Express Filipino pragmatic nuances via pure English periphrasis (`kindly`, `for the meantime`, `reportedly`)."
    ]
  }
}
```

## Thin Stdio MCP Server

In addition, `pheng-compiler` ships a zero-dependency JSON-RPC 2.0 server over `stdio` conforming to the Model Context Protocol specification (Model Context Protocol Specification, 2024–2025). You can launch it via `uv run pheng serve-mcp` or `uv run pheng-mcp`.

```json
{
  "mcpServers": {
    "pheng-compiler": {
      "command": "uv",
      "args": ["run", "--directory", "C:/path/to/pheng-compiler", "pheng-mcp"]
    }
  }
}
```

### Exposed MCP Tools

| Tool Name | Required Arguments | Optional Arguments | Behavior |
| --- | --- | --- | --- |
| `check_pheng` | `text` | `profile`, `strict`, `disabled_rules`, `session_id`, `reset_session` | Compiles draft text in a session-aware loop, enforcing `AI006` anti-shallow-patch checks, tracking `session_momentum`, and attaching diagnostic-aware `voice_rejuicer` (`rewrite_scope`, `targeted_tips`, `anti_shortcuts`). |
| `explain_rule` | `code` | `none` | Returns linguistic rationale, directive, and bad/good examples for a rule. |
| `list_rules` | `none` | `family`, `profile` | Lists rules with effective severities under the chosen profile. |
| `get_register_brief` | `none` | `profile` | Returns positive PhEng information order, research anchors, and DepEd-verified good/bad exemplars. |
| `get_writing_blueprint` | `none` | `profile`, `pattern`, `genre` | Returns upstream DepEd blueprint (Joos speech style, MATATAG text type, Four Properties, 8 Patterns of Development, or 7 genres including `shs_bound_thesis`). |
| `get_curriculum_map` | `none` | `pillar`, `key_stage` | Returns the DepEd K-12/MATATAG/SHS & CHED curriculum-to-rule knowledge graph. |

Furthermore, the MCP server exposes native prompts via `prompts/list` and `prompts/get`: `deped_pheng_drafting_protocol` and `deped_pheng_holistic_revision`.

## Python Library API and Syntax Backends

You can embed the compiler directly in custom Python agent pipelines via `PhengCompiler` or `compile_text`. By default, `pheng-compiler` uses `RuleBasedSyntaxAnalyzer`, which runs strictly on the Python standard library with zero external model downloads. Whenever deeper dependency parsing is desired, you may install the optional `spacy` extra (`uv sync --extra spacy`) and pass `backend="spacy"` to `PhengCompiler` or `--backend spacy` on the CLI, which invokes `SpacySyntaxAnalyzer` through the `SyntaxAnalyzer` protocol.

```python
from pheng_compiler import PhengCompiler, compile_text, evaluate_for_training

result = compile_text(
    "Thank you for your inquiry. We have already updated the records for your reference.",
    profile="formal",
    strict=True,
)
assert result.passed

reward = evaluate_for_training(
    "Thank you for your inquiry. We have already updated the records for your reference.",
    profile="formal",
)
assert reward.total_reward >= 0.80

compiler = PhengCompiler(backend="builtin")
meta = compiler.explain_rule("TENSE005")
```
