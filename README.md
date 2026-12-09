<a id="readme-top"></a>

<div align="center">

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![Python][python-shield]][python-url]
[![Zero Runtime Dependencies][deps-shield]][python-url]

  <br /><br />
  <a href="https://github.com/Keno-00/pheng-compiler">
    <img src="assets/pheng-banner.gif" alt="pheng-compiler Before and After Banner" width="960" />
  </a>

  <h1 align="center">pheng-compiler</h1>

  <p align="center">
    Deterministic Standard Philippine English prose compiler, DepEd–PhEng writing blueprint engine, and RLVR evaluation suite for AI agents.
    <br />
    <a href="#equip-your-ai-agent"><strong>Equip Your Agent »</strong></a>
    <br />
    <br />
    <a href="docs/rule-reference.md">Explore the Docs</a>
    &middot;
    <a href="https://github.com/Keno-00/pheng-compiler/issues/new?labels=bug">Report Bug</a>
    &middot;
    <a href="https://github.com/Keno-00/pheng-compiler/issues/new?labels=enhancement">Request Feature</a>
  </p>
</div>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#equip-your-ai-agent">Equip Your AI Agent</a></li>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#documentation">Documentation</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

---

## Equip Your AI Agent

Paste the prompt below into your AI coding assistant to install `pheng-compiler`, register its MCP tools, and equip the DepEd–Philippine English writing skill in one workflow. Compatible assistants include Claude Code, Cursor, Antigravity, Codex, and Windsurf:

```text
Install and equip pheng-compiler from https://github.com/Keno-00/pheng-compiler.git in my workspace tools or ~/.tools/pheng-compiler:

1. Clone the repository and sync dependencies with `uv sync --group dev`.
2. Register `pheng-mcp` in my MCP configuration (`command: "uv"`, `args: ["run", "--directory", "<ABSOLUTE_PATH_TO_PHENG_COMPILER>", "pheng-mcp"]`).
3. Equip the portable agent skill from `skills/deped-pheng-writer/SKILL.md` (or append `uv run --directory <ABSOLUTE_PATH_TO_PHENG_COMPILER> pheng export-prompt --target agents-md` to my global agent instructions).
4. Verify setup by running `uv run --directory <ABSOLUTE_PATH_TO_PHENG_COMPILER> pheng eval --format human` and confirming 100.0% pass / 0.0% false positives.
5. From now on, call `get_writing_blueprint` before drafting substantive Philippine English prose and verify drafts with `check_pheng` (`strict=true`) before delivery.
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## About The Project

`pheng-compiler` (`v1.0.0`) is a deterministic **DepEd–Philippine English** prose compiler, holistic writing blueprint engine, and RLVR evaluation harness for AI agents. Standard Philippine English is grounded across Philippine basic and tertiary education rather than treated as an informal afterthought. Specifically, the compiler codifies norms from the **DepEd K to 12 LAMC**, **MATATAG** for Grades 2–10, **CHED *Purposive Communication***, and four Senior High School subjects: *Reading and Writing Skills*, *Oral Communication in Context*, *Practical Research 1 & 2*, and *EAPP*.

Key capabilities of the compiler include the following components:

1. **Four DepEd Pillars and Holistic Rubric Scoring:** Every check maps to DepEd's *Four Properties of a Well-Written Text*: `organization`, `coherence_cohesion`, `language_use`, and `mechanics`. In addition, the compiler emits exact line spans, deterministic exit codes, and a positive `DepEdRubricReport`.
2. **Upstream Cognitive Blueprints and Portable Skill:** The blueprint module models all 8 DepEd *Patterns of Development*, Martin Joos's *Five Speech Styles*, and 7 *SHS/EAPP/Institutional Genres* including five-chapter `shs_bound_thesis` manuscripts. Teams can export these instructions directly via `pheng export-prompt` or install [SKILL.md](skills/deped-pheng-writer/SKILL.md).
3. **Corpus-Calibrated Voice Model (`0.0%` False Positives):** The 20-feature statistical model in `voice_model.py` balances AI-slop indicators with 5 positive DepEd structural signals: `lexical_reiteration_ratio`, `mean_sv_clarity`, `transition_role_diversity`, `clause_structure_balance`, and `clean_enumeration_ratio`. Across external Philippine journalism, ICE-PHI, and Senior High School Practical Research controls, `uv run pheng eval --format human` achieves a **100.0%** human pass rate and **0.0%** false-positive rate.
4. **Zero Runtime Dependencies and RLVR Reward API:** Core parsing, discourse analysis, CLI commands, MCP tooling, and `evaluate_for_training()` run strictly on Python 3.12+ standard library modules (`spaCy` optional).

### Built With

* [![Python][python-badge]][python-url]
* [![uv][uv-badge]][uv-url]
* [![MCP][mcp-badge]][mcp-url]
* [![Pytest][pytest-badge]][pytest-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Getting Started

To run `pheng-compiler` locally or connect it to an agent host, install the prerequisites below and sync the environment with `uv`.

### Prerequisites

* Python `>= 3.12`
* `uv` package manager (`pip install uv` or [official uv installer][uv-url])

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Keno-00/pheng-compiler.git
   cd pheng-compiler
   ```
2. Install the package and test suite:
   ```bash
   uv sync --group dev
   ```
3. Verify the installation against the DepEd–PhEng curriculum benchmark:
   ```bash
   uv run pheng eval --format human
   ```
4. Optional: install the `spaCy` dependency parser backend if you need `--backend spacy`:
   ```bash
   uv sync --extra spacy
   ```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Usage

### Command-Line Interface

```bash
# Check prose from stdin in JSON mode
echo "Thank you for your inquiry. We have already updated the records." | uv run pheng check --format json

# Verify a Senior High School thesis versus an international journal paper
uv run pheng check thesis.md --profile academic --strict
uv run pheng check paper.md --profile academic-intl --strict

# Inspect linguistic rationale and citations for any of the 51 rules
uv run pheng explain ACAD001

# Load the positive Standard PhEng voice brief or export agent instructions
uv run pheng brief --profile academic
uv run pheng export-prompt --target system --profile general
```

### Stdio MCP Server

Run the zero-dependency JSON-RPC 2.0 MCP server via `uv run pheng serve-mcp` or `uv run pheng-mcp`. This server exposes six tools: `check_pheng`, `explain_rule`, `list_rules`, `get_register_brief`, `get_writing_blueprint`, and `get_curriculum_map`. It also registers two native prompts, namely `deped_pheng_drafting_protocol` and `deped_pheng_holistic_revision`.

```json
{
  "mcpServers": {
    "pheng-compiler": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/pheng-compiler", "pheng-mcp"]
    }
  }
}
```

### Python API and RLVR Reward Evaluation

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

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Documentation

| Document | Scope |
| --- | --- |
| [Agent Integration Guide](docs/agent-integration.md) | Compile-fix loop, CLI schema, MCP tools and prompts, and RLVR `evaluate_for_training()` API. |
| [Rule Reference](docs/rule-reference.md) | Complete specification of all 51 cited rules, 4 DepEd pillars, six-profile severity matrix, and whitelist. |
| [Linguistic Foundation](docs/linguistic-foundation.md) | DepEd-first foundation, Outer Circle rationale, PhEng precedence, ICE-PHI norms, and academic stance. |
| [References and Cross-Reference](docs/references.md) | Annotated bibliography mapping DepEd, CHED, Philippine English, statutory, and 2025–2026 AI-slop sources. |
| [Portable Agent Skill](skills/deped-pheng-writer/SKILL.md) | Ready-to-equip agent skill generated from live registry rules and DepEd patterns. |

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Roadmap

- [x] Deterministic 51-rule compiler anchored to DepEd's *Four Properties of a Well-Written Text*
- [x] Six Martin Joos speech-style register profiles (`general`, `formal`, `technical`, `terse`, `academic`, `academic-intl`)
- [x] 20-feature corpus-calibrated PhEng-vs-AI voice model with SHS Practical Research bound thesis controls
- [x] Zero-dependency `stdio` MCP server, portable agent skill exporter, and RLVR `evaluate_for_training()` harness
- [ ] Prebuilt PyPI wheel release and CI workflow badge integration
- [ ] Expanded SHS humanities and TVL strand bound-research evaluation corpora

See the [open issues](https://github.com/Keno-00/pheng-compiler/issues) for a full list of proposed features and known issues.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Contributing

Contributions strengthen Philippine English NLP tooling and curriculum coverage across academic and professional domains. Follow the standard pull-request steps below to contribute:

1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/amazing-rule`).
3. Verify your changes pass `uv run pytest -v`, `uv run pheng eval --format human`, and strict self-compilation.
4. Commit your changes (`git commit -m "feat: add amazing rule"`).
5. Push to the branch (`git push origin feature/amazing-rule`) and open a pull request.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## License

License metadata is managed in the repository root (`https://github.com/Keno-00/pheng-compiler`). Add a `LICENSE` file before PyPI publication if you plan to distribute under MIT or Apache-2.0.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Contact

Repository Maintainer: **Keno** — [@Keno-00](https://github.com/Keno-00)  
Project Link: [https://github.com/Keno-00/pheng-compiler](https://github.com/Keno-00/pheng-compiler)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Acknowledgments

* **Department of Education (DepEd)** K to 12 LAMC, MATATAG Curriculum, and Senior High School *Reading and Writing Skills*, *Oral Communication*, *Practical Research 1 & 2*, and *EAPP* frameworks
* **Commission on Higher Education (CHED)** *Purposive Communication* (CMO No. 20, s. 2013)
* **Philippine English Corpus Linguistics:** Teodoro A. Llamzon, Andrew Gonzalez, Ma. Lourdes S. Bautista, Ariane Macalinga Borlongan, Danilo T. Dayag, Leah E. Gustilo, Leonisa A. Mojica, Isabel Pefianco Martin, and Jenifer B. Gamad
* **Empirical Discourse and AI-Slop Research:** M. A. K. Halliday, Ruqaiya Hasan, Ken Hyland, Douglas Biber, Bethany Gray, Samuel Paech, Chantal Shaib, and Ben Markey
* **README Structure:** [othneildrew/Best-README-Template](https://github.com/othneildrew/Best-README-Template)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

[contributors-shield]: https://img.shields.io/github/contributors/Keno-00/pheng-compiler.svg?style=for-the-badge
[contributors-url]: https://github.com/Keno-00/pheng-compiler/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/Keno-00/pheng-compiler.svg?style=for-the-badge
[forks-url]: https://github.com/Keno-00/pheng-compiler/network/members
[stars-shield]: https://img.shields.io/github/stars/Keno-00/pheng-compiler.svg?style=for-the-badge
[stars-url]: https://github.com/Keno-00/pheng-compiler/stargazers
[issues-shield]: https://img.shields.io/github/issues/Keno-00/pheng-compiler.svg?style=for-the-badge
[issues-url]: https://github.com/Keno-00/pheng-compiler/issues
[python-shield]: https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white
[deps-shield]: https://img.shields.io/badge/Dependencies-Zero-2E8555?style=for-the-badge
[python-badge]: https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/
[uv-badge]: https://img.shields.io/badge/uv-Package%20Manager-DE5FE9?style=for-the-badge
[uv-url]: https://docs.astral.sh/uv/
[mcp-badge]: https://img.shields.io/badge/MCP-Stdio%20Server-111111?style=for-the-badge
[mcp-url]: https://modelcontextprotocol.io/
[pytest-badge]: https://img.shields.io/badge/Pytest-175%20Passing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white
[pytest-url]: https://docs.pytest.org/
