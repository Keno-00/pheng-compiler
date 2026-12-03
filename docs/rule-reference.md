# Rule Reference

`pheng-compiler` enforces 24 deterministic rules organized across six linguistic families: `AI`, `PUR`, `DISC`, `PRAG`, `LEX`, and `TENSE`. In addition, context profiles adjust effective severities without mutating the underlying prose.

## Profile Severity Matrix

In default mode, only `error` diagnostics trigger `exit_code = 1`. When `--strict` is enabled, `warning` diagnostics are promoted to `error` for gating.

| Code | Family | `general` | `formal` | `technical` | `academic` |
| --- | --- | --- | --- | --- | --- |
| `AI001` | `AI` | `error` | `error` | `error` | `error` |
| `AI002` | `AI` | `warning` | `warning` | `warning` | `warning` |
| `AI003` | `AI` | `error` | `error` | `error` | `error` |
| `AI004` | `AI` | `warning` | `warning` | `warning` | `warning` |
| `PUR001` | `PUR` | `error` | `error` | `error` | `error` |
| `PUR002` | `PUR` | `error` | `error` | `error` | `error` |
| `PUR003` | `PUR` | `warning` | `warning` | `warning` | `warning` |
| `DISC001` | `DISC` | `warning` | `warning` | `disabled` | `warning` |
| `DISC002` | `DISC` | `warning` | `warning` | `warning` | `warning` |
| `DISC003` | `DISC` | `info` | `warning` | `info` | `warning` |
| `DISC004` | `DISC` | `warning` | `warning` | `warning` | `warning` |
| `PRAG001` | `PRAG` | `warning` | `warning` | `warning` | `warning` |
| `PRAG002` | `PRAG` | `warning` | `warning` | `warning` | `warning` |
| `PRAG003` | `PRAG` | `info` | `warning` | `disabled` | `error` |
| `PRAG004` | `PRAG` | `info` | `info` | `disabled` | `disabled` |
| `LEX001` | `LEX` | `warning` | `warning` | `warning` | `warning` |
| `LEX002` | `LEX` | `info` | `info` | `disabled` | `info` |
| `LEX003` | `LEX` | `info` | `info` | `info` | `warning` |
| `LEX004` | `LEX` | `warning` | `error` | `warning` | `error` |
| `TENSE001` | `TENSE` | `warning` | `warning` | `warning` | `warning` |
| `TENSE002` | `TENSE` | `warning` | `warning` | `warning` | `warning` |
| `TENSE003` | `TENSE` | `warning` | `warning` | `warning` | `warning` |
| `TENSE004` | `TENSE` | `error` | `error` | `error` | `error` |
| `TENSE005` | `TENSE` | `warning` | `warning` | `warning` | `warning` |

## `AI` Family: Anti-AI-Prose and Western Cadence Detox

These rules remove synthetic LLM stock boilerplate and British spelling drift so prose aligns with Philippine orthographic and expository norms (Bautista, 2000; Bautista, Lising, & Dayag, 2004).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `AI001` | Generic Western LLM Cliché | Stock AI phrases such as `delve into`, `rich tapestry`, `in today's fast-paced world`, `game-changer`, and `without further ado`. | Replace stock metaphors with direct, concrete Standard PhEng wording. |
| `AI002` | Formulaic LLM Contrast Cadence | Staged binary contrasts such as `not just X, but Y` and `it is not about X, it is about Y`. | Rewrite using direct coordination or an explicit causal clause. |
| `AI003` | British/Commonwealth Orthography Drift | Commonwealth spellings such as `colour`, `favour`, `organise`, `centre`, `programme`, and `analyse`. | Convert to American-aligned Standard Philippine English spelling. |
| `AI004` | Excessive Em-Dash Cadence | High em-dash density (`3+` occurrences exceeding profile per-100-word threshold). | Replace excess em-dashes with commas, relative clauses, or explicit conjunctions. |

## `PUR` Family: Pure-English / Anti-Taglish Guard

Grounded in the monolingual acrolectal boundary (Llamzon, 1969; Bautista & Bolton, 2008), these rules ensure AI agents do not overcorrect into Taglish or patronizing cultural tropes.

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PUR001` | Tagalog Discourse Particle in Pure PhEng | Enclitics and particles such as `po`, `opo`, `naman`, `lang`, `kasi`, `daw`, `raw`, `pala`, `yata`, `muna`, and `ba`. | Remove the Tagalog particle and render its nuance via Standard PhEng periphrasis. |
| `PUR002` | Tagalog Lexical Code-Switching | Tagalog words mixed into English prose such as `kumusta`, `salamat`, `pero`, `tapos`, `siguro`, and `ingat`. | Replace with educated Standard Philippine English equivalents. |
| `PUR003` | Patronizing or Stereotypical Cultural Opener | Tokenistic openers such as `Mabuhay!` or `As a Filipino, you know...`. | Open with a natural, respectful greeting or direct topic framing. |

## `DISC` Family: Discourse Framing and Structural Cadence

These rules enforce cohesive paragraph transitions and balanced sentence rhythm based on Philippine advisory discourse patterns (Gonzalez, 1983; Bautista, 2000).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `DISC001` | Abrupt Unframed Imperative Opening | Responses opening immediately with consecutive unframed bare imperatives (`disabled` in `technical`). | Add a brief contextual framing sentence before issuing steps. |
| `DISC002` | Choppy Staccato or Run-On Cadence | Consecutive micro-sentences under 7 words (`max_choppy_run`) or run-on sentences over 48 words. | Combine staccato bursts with transitions or split dense walls with context fronted. |
| `DISC003` | Missing Discourse Signposting in Multi-Paragraph Prose | Three or more substantive paragraphs lacking logical connectors (`However`, `In addition`, `Consequently`). | Insert explicit paragraph transitions to show sequence, contrast, or causality. |
| `DISC004` | Over-Fragmented AI Bullet Bloat | Streaks of bold-lead single-line bullets (`max_bullet_streak`) without prose synthesis. | Synthesize related points into cohesive paragraphs or tighter grouped items. |

## `PRAG` Family: Pragmatics and Polite Register

Philippine professional discourse balances interpersonal warmth with steady register consistency (Gonzalez, 1983; Borlongan, 2022).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PRAG001` | Overly Blunt or Brusque Directive | Dismissive Western directives such as `Obviously,`, `Just do`, `Simply run`, and `you failed to`. | Soften into constructive, courteous PhEng (`please`, `kindly`, `it appears that`). |
| `PRAG002` | Register Clash (Startup Jargon or Archaic Legalese) | Silicon Valley slang (`crushing it`, `double-click on`, `low-hanging fruit`) or archaic legalese (`heretofore`, `aforementioned`). | Use clear, accessible educated Standard Philippine English. |
| `PRAG003` | Informal Contraction in Educated/Formal Register | Contractions such as `don't`, `can't`, `won't`, and `gonna` (`disabled` in `technical`). | Expand contractions to full forms (`do not`, `cannot`) in formal and academic writing. |
| `PRAG004` | Abrupt Closing on Multi-Paragraph Advisory Response | Substantive three-paragraph guidance ending without a brief courteous closing (`disabled` in `technical` and `academic`). | Close concisely with a non-sycophantic offer of clarification (`Please let me know...`). |

## `LEX` Family: ICE-PHI Lexical Norms and Whitelist

`pheng-compiler` distinguishes established Standard Philippine English features from non-standard errors (Gonzalez, 1983; Bautista, 2000; Bautista, Lising, & Dayag, 2004).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `LEX001` | Culturally Bound US/UK Idiom | Foreign idioms such as `ballpark figure`, `out of left field`, `kick the can down the road`, and `quid`. | Replace with concrete, internationally intelligible Standard PhEng. |
| `LEX002` | Uncontextualized US Units or Timezone | US-only references (`EST`, `PST`, `Fahrenheit`, `miles`) when `PHT` or `UTC+8` is absent (`disabled` in `technical`). | Pair foreign units or timezones with Philippine equivalents (`PHT`, Celsius, km). |
| `LEX003` | Stiff Corporate Wordiness | Bloated phrases such as `utilize`, `at this point in time`, `in order to`, and `avail yourself of`. | Prefer crisp equivalents (`use`, `currently`, `to`, or standard PhEng `avail of`). |
| `LEX004` | Non-Standard Grammatical Form | Forms such as `irregardless`, `could of`, `should of`, `alot`, and (`formal`/`academic`) `cope up with`. | Correct to educated Standard Philippine English forms. |

The lexical module explicitly whitelists researched ICE-PHI Standard Philippine English expressions in `WHITELISTED_PHENG_FORMS` so they never trigger false positives: `avail of`, `for a while`, `based from`, `fill up`, `in the meantime`, `for the meantime`, `kindly`, `for your reference`, `rest assured`, and `please be advised`.

## `TENSE` Family: Temporal Aspect, Calques, Periphrasis, and Topic-Comment Structure

Grounded in contrastive Tagalog–English morphosyntax (Schachter & Otanes, 1972; Bautista, 2004), these rules address how Filipino aspectual and discourse categories map into Standard PhEng.

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `TENSE001` | Flattened Temporal / Aspectual Sequence | Three or more simple-tense verb chains across clauses without perfect aspect or temporal markers (`already`, `still`, `previously`). | Disambiguate completed versus ongoing states using perfect auxiliaries or temporal anchors. |
| `TENSE002` | Unmotivated Tense-Aspect Shift Across Clauses | Coordinate clauses shifting between past and present without subordination or a temporal anchor. | Align clause tenses or supply an explicit temporal frame (`earlier ... now`). |
| `TENSE003` | Awkward Evidential / Mirative Calque | Stacked hedging calques such as `it is said that maybe`, `they say apparently`, and `as what they say`. | Use crisp PhEng evidential periphrasis (`reportedly`, `it appears that`, `as it turns out`). |
| `TENSE004` | Malformed Literal Tagalog-to-English Calque | Literal transfers such as `open the light`, `close the computer`, `for a while only`, `pass the paper already`, and `repeat again`. | Replace with idiomatic Standard Philippine English periphrasis. |
| `TENSE005` | Buried Contextual Anchor (Topic-Comment Structure) | Long sentences exceeding the profile word threshold that place `because`, `although`, `since`, `provided that`, or `given that` at the end. | Front the contextual, causal, or conditional frame before presenting the main clause. |
