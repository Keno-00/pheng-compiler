# Rule Reference

`pheng-compiler` enforces 26 strictly cited rules organized across seven linguistic families: `AI`, `PUR`, `DISC`, `PRAG`, `LEX`, `TENSE`, and `ACAD`. Every rule must declare verified scholarly or statutory citations alongside its `evidence_tier` at registration time, while six context profiles (`general`, `formal`, `technical`, `terse`, `academic`, and `academic-intl`) adjust effective severities without mutating the underlying prose.

## Profile Severity Matrix

In addition, only `error` diagnostics trigger `exit_code = 1` in default mode; when `--strict` is enabled, `warning` diagnostics are promoted to `error` for gating.

| Code | Family | `general` | `formal` | `technical` | `terse` | `academic` | `academic-intl` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `AI001` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI002` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI003` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI004` | `AI` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `PUR001` | `PUR` | `error` | `error` | `error` | `error` | `error` | `error` |
| `PUR002` | `PUR` | `error` | `error` | `error` | `error` | `error` | `error` |
| `PUR003` | `PUR` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `DISC001` | `DISC` | `warning` | `warning` | `disabled` | `disabled` | `warning` | `warning` |
| `DISC003` | `DISC` | `info` | `warning` | `info` | `disabled` | `warning` | `warning` |
| `DISC004` | `DISC` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `DISC005` | `DISC` | `warning` | `warning` | `disabled` | `disabled` | `warning` | `warning` |
| `PRAG001` | `PRAG` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `PRAG003` | `PRAG` | `info` | `warning` | `disabled` | `disabled` | `error` | `error` |
| `PRAG004` | `PRAG` | `disabled` | `info` | `disabled` | `disabled` | `disabled` | `disabled` |
| `LEX002` | `LEX` | `info` | `info` | `disabled` | `info` | `info` | `info` |
| `LEX003` | `LEX` | `info` | `info` | `info` | `info` | `warning` | `warning` |
| `LEX004` | `LEX` | `warning` | `error` | `warning` | `warning` | `error` | `error` |
| `TENSE001` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `TENSE002` | `TENSE` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `TENSE003` | `TENSE` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `TENSE004` | `TENSE` | `error` | `error` | `error` | `error` | `error` | `error` |
| `TENSE005` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `ACAD001` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |
| `ACAD002` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |
| `ACAD003` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` |
| `ACAD004` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |

## `AI` Family: Anti-AI-Prose and Western Cadence Detox

These rules remove empirically overrepresented LLM stock boilerplate and British spelling drift while preserving legitimate Philippine metadiscourse frame markers under `PhEng > AI-Slop` precedence (Bautista, 2000; Paech et al., 2026; Shaib et al., 2026).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `AI001` | Generic Western LLM Cliché | Synthetic stock phrases such as `delve into`, `rich tapestry`, `in today's fast-paced world`, and `game-changer`, while excluding formal PhEng markers like `it is important to note that`. | Replace stock metaphors with direct, concrete Standard PhEng wording. |
| `AI002` | Formulaic LLM Contrast Cadence | Symmetrical negative parallelisms such as `not just X, but Y` and `it is not about X, it is about Y`. | Rewrite using direct coordination or an explicit causal clause. |
| `AI003` | British/Commonwealth Orthography Drift | Commonwealth spellings such as `colour`, `favour`, `organise`, `centre`, `programme`, and `analyse`. | Convert to American-aligned Standard Philippine English spelling. |
| `AI004` | Structural Rhetorical-Scaffolding Overload | Document-level clustering of 3-item tricolon lists, binary antitheses, and dramatic mid-sentence colon reveals (`stylometry.py`, `disabled` in `terse`). | Break up symmetrical rhetorical templates into varied clauses and direct statements. |

## `PUR` Family: Pure-English / Anti-Taglish Guard

Grounded in the monolingual acrolectal boundary (Llamzon, 1969; Bautista & Bolton, 2008) and 2026 Outer-Circle caricature findings (Park, Jeong, & Kim, 2026), these rules ensure AI agents do not overcorrect into Taglish or patronizing tropes.

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PUR001` | Tagalog Discourse Particle in Pure PhEng | Enclitics and particles such as `po`, `opo`, `naman`, `lang`, `kasi`, `daw`, `raw`, `pala`, `yata`, `muna`, and `ba`. | Remove the Tagalog particle and render its nuance via Standard PhEng periphrasis. |
| `PUR002` | Tagalog Lexical Code-Switching | Tagalog words mixed into English prose such as `kumusta`, `salamat`, `pero`, `tapos`, `siguro`, and `ingat`. | Replace with educated Standard Philippine English equivalents. |
| `PUR003` | Patronizing or Stereotypical Cultural Opener | Tokenistic openers such as `Mabuhay!` or `As a Filipino, you know...`. | Open with a natural, respectful greeting or direct topic framing. |

## `DISC` Family: Discourse Framing and Structural Cadence

These rules enforce cohesive paragraph transitions and prevent synthetic bullet bloat based on Philippine discourse studies and 2026 AI-slop taxonomies (Gonzalez, 1983; Gamad et al., 2024; Shaib et al., 2026).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `DISC001` | Abrupt Unframed Imperative Opening | Responses opening immediately with consecutive unframed bare imperatives (`disabled` in `technical`). | Add a brief contextual framing sentence before issuing steps. |
| `DISC003` | Missing Discourse Signposting in Multi-Paragraph Prose | Three or more substantive paragraphs lacking logical connectors (`However`, `In addition`, `Consequently`). | Insert explicit paragraph transitions to show sequence, contrast, or causality. |
| `DISC004` | Over-Fragmented AI Bullet Bloat | Streaks of bold-lead single-line bullets (`max_bullet_streak`) without prose synthesis. | Synthesize related points into cohesive paragraphs or tighter grouped items. |
| `DISC005` | Clipped Paratactic Sentence Flatness | Runs of 3+ short, single-clause sentences lacking subordination or opening signposts (`disabled` in `technical` and `terse`). | Combine clipped sentences with subordination or link them with explicit transitions. |

## `PRAG` Family: Pragmatics and Polite Register

Philippine professional discourse balances interpersonal courtesy with steady register consistency (Gonzalez, 1983; Bautista, 2000; Gustilo et al., 2018/2019).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PRAG001` | Overly Blunt or Brusque Directive | Dismissive Western directives such as `Obviously,`, `Just do`, `Simply run`, and `you failed to`. | Soften into constructive, courteous PhEng (`please`, `kindly`, `it appears that`). |
| `PRAG003` | Informal Contraction in Educated/Formal Register | Contractions such as `don't`, `can't`, `won't`, and `gonna` (`disabled` in `technical`). | Expand contractions to full forms (`do not`, `cannot`) in formal and academic writing. |
| `PRAG004` | Abrupt Closing on Formal Correspondence or Advisory | Multi-paragraph formal correspondence ending without a courteous closing (`formal` profile only). | Close concisely with a courteous formula (`Please let me know...`). |

## `LEX` Family: ICE-PHI Lexical Norms, Whitelist, and Statutory Standards

`pheng-compiler` distinguishes established Standard Philippine English features from non-standard errors (Gonzalez, 1983; Bautista, 2000; Bautista, Lising, & Dayag, 2004) and incorporates statutory Philippine measurement standards (RA 10535; BP Blg. 8).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `LEX002` | Uncontextualized US Units or Timezone | US-only references (`EST`, `PST`, `Fahrenheit`, `miles`) when `PHT` or `UTC+8` is absent (`disabled` in `technical`). | Pair foreign units or timezones with Philippine equivalents (`PHT`, Celsius, km). |
| `LEX003` | Stiff Corporate Wordiness | Bloated phrases such as `utilize`, `at this point in time`, `in order to`, and `avail yourself of`. | Prefer crisp equivalents (`use`, `currently`, `to`, or standard PhEng `avail of`). |
| `LEX004` | Non-Standard Grammatical Form | Forms such as `irregardless`, `could of`, `should of`, `alot`, and (`formal`/`academic`/`academic-intl`) `cope up with`. | Correct to educated Standard Philippine English forms. |

The lexical module explicitly whitelists researched ICE-PHI Standard Philippine English expressions in `WHITELISTED_PHENG_FORMS` so they never trigger false positives: `avail of`, `for a while`, `based from`, `fill up`, `in the meantime`, `for the meantime`, `kindly`, `for your reference`, `rest assured`, and `please be advised`.

## `TENSE` Family: Temporal Aspect, Calques, Periphrasis, and Topic-Comment Structure

Grounded in contrastive Tagalog–English morphosyntax (Schachter & Otanes, 1972; Bautista, 2004; Borlongan, 2022), these rules address how Filipino aspectual and discourse categories map into Standard PhEng.

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `TENSE001` | Flattened Temporal / Aspectual Sequence | Three or more simple-tense verb chains across clauses without perfect aspect or temporal markers (`already`, `still`, `previously`). | Disambiguate completed versus ongoing states using perfect auxiliaries or temporal anchors. |
| `TENSE002` | Unmotivated Tense-Aspect Shift Across Clauses | Coordinate clauses shifting between past and present without subordination or a temporal anchor. | Align clause tenses or supply an explicit temporal frame (`earlier ... now`). |
| `TENSE003` | Awkward Evidential / Mirative Calque | Stacked hedging calques such as `it is said that maybe`, `they say apparently`, and `as what they say`. | Use crisp PhEng evidential periphrasis (`reportedly`, `it appears that`, `as it turns out`). |
| `TENSE004` | Malformed Literal Tagalog-to-English Calque | Literal transfers such as `open the light`, `close the computer`, `for a while only`, `pass the paper already`, and `repeat again`. | Replace with idiomatic Standard Philippine English periphrasis. |
| `TENSE005` | Buried Contextual Anchor (Topic-Comment Structure) | Long sentences exceeding the profile word threshold that place `because`, `although`, `since`, `provided that`, or `given that` at the end. | Front the contextual, causal, or conditional frame before presenting the main clause. |

## `ACAD` Family: Philippine Academic and Thesis Prose

Active exclusively in `academic` and `academic-intl`, these rules codify empirical research on Philippine academic stance, informality leakage, thesis lexicogrammar, and mandative subjunctive choices (Mojica, 2005; Borlongan, 2017; Gustilo et al., 2018/2019; Gamad et al., 2024).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `ACAD001` | Uncalibrated Academic Over-Boosting | Dogmatic boosters such as `proves beyond doubt`, `undeniably proves`, and `100% confirms`. | Replace with calibrated hedges (`suggests`, `indicates`, `appears to`). |
| `ACAD002` | Informality Leakage in Academic/Thesis Prose | Colloquial fillers (`a lot of`, `kind of`, `pretty much`, `basically`, `huge`) and exclamation marks `!` in body prose. | Replace with precise academic vocabulary and declarative punctuation. |
| `ACAD003` | Localized Philippine Thesis Lexicogrammar | `wherein`, `the researcher`, and `the researchers` (`disabled` in `academic`; `warning` in `academic-intl`). | For international journals, revise to `in which`/`where` and `this study`/`we`. |
| `ACAD004` | British Mandative `should` Drift | Recommendation clauses using `should` (`recommended that the unit should adopt`). | Use the American-aligned bare mandative subjunctive (`recommended that the unit adopt`). |
