# Rule Reference

`pheng-compiler` enforces **51 strictly cited rules** mapped primarily to DepEd's **Four Properties of a Well-Written Text** (`organization`, `coherence_cohesion`, `language_use`, `mechanics`). The compiler also maintains compatibility across seven legacy rule families: `AI`, `PUR`, `DISC`, `PRAG`, `LEX`, `TENSE`, and `ACAD`. Every rule must declare verified scholarly, curriculum, or statutory citations alongside its `evidence_tier`, `deped_pillar`, `deped_competency`, and positive `deped_goal` at registration time. Six context profiles adjust effective rule severities without mutating the underlying prose: `general`, `formal`, `technical`, `terse`, `academic`, and `academic-intl`.

## Profile Severity Matrix

In addition, only `error` diagnostics trigger `exit_code = 1` in default mode; when `--strict` is enabled, `warning` diagnostics are promoted to `error` for gating.

| Code | Family | `general` | `formal` | `technical` | `terse` | `academic` | `academic-intl` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `AI001` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI002` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI003` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI004` | `AI` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `AI005` | `AI` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `AI006` | `AI` | `error` | `error` | `error` | `error` | `error` | `error` |
| `AI007` | `AI` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `PUR001` | `PUR` | `error` | `error` | `error` | `error` | `error` | `error` |
| `PUR002` | `PUR` | `error` | `error` | `error` | `error` | `error` | `error` |
| `PUR003` | `PUR` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `DISC001` | `DISC` | `warning` | `warning` | `disabled` | `disabled` | `warning` | `warning` |
| `DISC003` | `DISC` | `info` | `warning` | `info` | `disabled` | `warning` | `warning` |
| `DISC004` | `DISC` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `DISC005` | `DISC` | `warning` | `warning` | `disabled` | `disabled` | `warning` | `warning` |
| `DISC006` | `DISC` | `disabled` | `warning` | `disabled` | `disabled` | `warning` | `error` |
| `DISC007` | `DISC` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `DISC008` | `DISC` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `DISC009` | `DISC` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `PRAG001` | `PRAG` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `PRAG003` | `PRAG` | `info` | `warning` | `disabled` | `disabled` | `error` | `error` |
| `PRAG004` | `PRAG` | `disabled` | `info` | `disabled` | `disabled` | `disabled` | `disabled` |
| `PRAG005` | `PRAG` | `warning` | `warning` | `disabled` | `disabled` | `warning` | `error` |
| `LEX002` | `LEX` | `info` | `info` | `disabled` | `info` | `info` | `info` |
| `LEX003` | `LEX` | `info` | `info` | `info` | `info` | `warning` | `warning` |
| `LEX004` | `LEX` | `warning` | `error` | `warning` | `warning` | `error` | `error` |
| `LEX005` | `LEX` | `warning` | `error` | `warning` | `warning` | `error` | `error` |
| `LEX006` | `LEX` | `warning` | `error` | `warning` | `warning` | `error` | `error` |
| `LEX007` | `LEX` | `error` | `error` | `error` | `error` | `error` | `error` |
| `LEX008` | `LEX` | `warning` | `error` | `warning` | `warning` | `error` | `error` |
| `LEX009` | `LEX` | `warning` | `warning` | `warning` | `warning` | `warning` | `error` |
| `TENSE001` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `TENSE002` | `TENSE` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `TENSE003` | `TENSE` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `TENSE004` | `TENSE` | `error` | `error` | `error` | `error` | `error` | `error` |
| `TENSE005` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `TENSE006` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `error` |
| `TENSE007` | `TENSE` | `warning` | `warning` | `warning` | `disabled` | `warning` | `error` |
| `TENSE008` | `TENSE` | `warning` | `warning` | `warning` | `warning` | `warning` | `warning` |
| `ACAD001` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |
| `ACAD002` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |
| `ACAD003` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` |
| `ACAD004` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` | `error` |
| `ACAD005` | `ACAD` | `disabled` | `disabled` | `disabled` | `disabled` | `disabled` | `warning` |
| `ORG001` | `DISC` (`organization`) | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `COH001` | `DISC` (`coherence_cohesion`) | `info` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `LANG001` | `PRAG` (`language_use`) | `warning` | `warning` | `warning` | `disabled` | `disabled` | `disabled` |
| `MECH001` | `LEX` (`mechanics`) | `error` | `error` | `error` | `disabled` | `error` | `error` |
| `MECH002` | `LEX` (`mechanics`) | `error` | `error` | `error` | `error` | `error` | `error` |
| `MECH003` | `DISC` (`mechanics`) | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `MECH004` | `DISC` (`mechanics`) | `warning` | `warning` | `warning` | `disabled` | `warning` | `warning` |
| `MECH005` | `LEX` (`mechanics`) | `info` | `warning` | `disabled` | `disabled` | `warning` | `warning` |

## `AI` Family: Anti-AI-Prose and Western Cadence Detox

These rules remove empirically overrepresented LLM stock boilerplate and British spelling drift. At the same time, the rules protect legitimate Philippine metadiscourse frame markers under `PhEng > AI-Slop` precedence (Bautista, 2000; Paech et al., 2026; Shaib et al., 2026).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `AI001` | Generic Western LLM Cliché | Synthetic stock metaphors (`delve into`, `rich tapestry`, `earn its keep`, `game-changer`) and decorative warm-up openers (`when it comes to`, `in an era of`), while excluding formal PhEng markers like `it is important to note that`. | Discard hype metaphors and warm-up filler and rewrite the sentence directly around the concrete fact. |
| `AI002` | Formulaic LLM Contrast Cadence | Symmetrical negative parallelisms (`not just X, but Y`, `isn't just X—it unlocks Y`) and unprompted phantom foils (`many people assume`, `far from being merely`, `unlike generic approaches that merely`). | Discard unprompted phantom foils and rewrite the sentence directly around the actual claim. |
| `AI003` | British/Commonwealth Orthography Drift | Commonwealth spellings (`colour`, `organise`, `programme`, `emphasise`, `summarise`, `towards`, `grey`, `practise`, `licence`, `judgement`). | Convert to American-aligned Standard Philippine English spelling. |
| `AI004` | Structural Rhetorical-Scaffolding Overload | Document-level clustering of 3-item tricolon lists, binary antitheses, and dramatic mid-sentence colon reveals (`stylometry.py`, `disabled` in `terse`). | Break up symmetrical rhetorical templates into varied clauses and direct statements. |
| `AI005` | Distributional Stylometric Monotony or RLHF Lexical Drift | Whole-document statistical AI signatures: metronomic sentence-length uniformity (`CV < 0.20`), repetitive opener collapse (`opener_entropy < 0.72`), or dense RLHF buzzword clusters (`>= 4` markers and `>= 2.2 / 100 words`, `disabled` in `terse`). | Redraft monotonous or buzzword-dense paragraphs with varied sentence lengths, distinct openers, and concrete Standard PhEng wording. |
| `AI006` | Shallow Synonym-Patch on Rewrite-Required Sentence | Enforced via `CompileSession`, `pheng-mcp`, or `pheng check --prev-draft`: flags lazy synonym swaps (`>= 72%` skeleton overlap) inside previously flagged hype or phantom-foil sentences. | Discard the previously flagged sentence skeleton completely and rewrite directly around the concrete fact. |
| `AI007` | Corpus-Calibrated Statistical AI-Voice Drift | Zero-dependency logistic model (`voice_model.py`, calibrated on real Philippine news/agency/university prose vs. raw LLM outputs) flagging drafts with `p_ai >= 0.72` and reporting top structural signals (`disabled` in `terse`). | Redraft paragraphs using concrete Philippine English nominal end-weight, explicit transitions, and direct factual framing. |

## `PUR` Family: Pure-English / Anti-Taglish Guard

Grounded in the monolingual acrolectal boundary (Llamzon, 1969; Bautista & Bolton, 2008) and 2026 Outer-Circle caricature findings (Park, Jeong, & Kim, 2026), these rules ensure AI agents do not overcorrect into Taglish or patronizing tropes while guarding all-caps acronyms (`BA`, `PO`) and English homographs (`raw data`, `loud din`).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PUR001` | Tagalog Discourse Particle in Pure PhEng | Enclitics and particles (`po`, `opo`, `naman`, `lang`, `kasi`, `daw`, `raw`, `din`/`rin`, `nga`, `pala`, `yata`, `muna`, `ba`, `di ba`, `bale`, `kaso`, `kumbaga`) with acronym and homograph guards. | Remove the Tagalog particle and render its nuance via Standard PhEng periphrasis. |
| `PUR002` | Tagalog Lexical Code-Switching | Tagalog words mixed into English prose such as `kumusta`, `salamat`, `pero`, `tapos`, `siguro`, and `ingat`. | Replace with educated Standard Philippine English equivalents. |
| `PUR003` | Patronizing or Stereotypical Cultural Opener | Tokenistic openers such as `Mabuhay!` or `As a Filipino, you know...`. | Open with a natural, respectful greeting or direct topic framing. |

## `DISC` Family: Discourse Framing and Structural Cadence

These rules enforce cohesive paragraph transitions, explicit formal signposts, paced cause-and-effect clauses, and prose synthesis (Gonzalez, 1983; Hyland, 2005; Hyland & Jiang, 2017; Gustilo et al., 2018/2019; Gamad et al., 2024; Markey et al., 2024; Shaib et al., 2026).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `DISC001` | Abrupt Unframed Imperative Opening | Responses opening immediately with consecutive unframed bare imperatives (`disabled` in `technical` and `terse`). | Add a brief contextual framing sentence before issuing steps. |
| `DISC003` | Missing Discourse Signposting in Multi-Paragraph Prose | Three or more substantive paragraphs lacking logical connectors (`However`, `In addition`, `Consequently`). | Insert explicit paragraph transitions to show sequence, contrast, or causality. |
| `DISC004` | Over-Fragmented AI Bullet Bloat | Streaks of bold-lead single-line bullets (`max_bullet_streak`) without prose synthesis. | Synthesize related points into cohesive paragraphs or tighter grouped items. |
| `DISC005` | Clipped Paratactic Sentence Flatness | Runs of 3+ short, single-clause sentences lacking subordination or opening signposts (`disabled` in `technical` and `terse`). | Combine clipped sentences with subordination or link them with explicit transitions. |
| `DISC006` | Colloquial Resultative or Bare Purpose `so` in Formal/Academic Prose | Spoken-register resultative `, so`, sentence-initial `So,`, and AST-verified bare clausal purpose `so <NP> <verb>` (without `that` or comma) in `formal`, `academic`, and `academic-intl` registers. | Break casual `, so` or bare purpose `so` clauses into paced sentences linked by explicit consequence signposts (`Consequently,`, `Thus,`, `Therefore,`). |
| `DISC007` | Register Momentum Decay Across Long Prose | Compares opening-half versus tail-half diagnostic density across 4+ substantive paragraphs (`disabled` in `terse`) to catch long-context drift back into RLHF defaults. | Revise the second half of the draft to maintain the Standard PhEng discipline of the opening paragraphs. |
| `DISC008` | Compressed LLM Trailing Payoff Clause / Unpaced Consequence | Flags compressed right-branching payoff tails (`while allowing...`, `, enabling...`, `...so teams can publish faster`, `before deadlines slip`, and long-sentence `, which allows/enables/ensures...` consequence tack-ons) (`disabled` in `terse`). | Break compressed trailing clauses into paced consequence sentences (`Consequently,`, `Thus,`, `Therefore,`) or end on a concrete noun phrase. |
| `DISC009` | Nominal Pre-Modification Compression, Parenthetical Cargo-Dump, or Overloaded Enumeration | Flags compressed AI-academic packing across all prose profiles (`disabled` in `terse`): heavy non-citation parenthetical list dumps (`4+` items or `12+` words), stacked hyphenated compound pre-modifiers, and independent clauses forced onto the end of an enumeration sentence (DepEd K-12/MATATAG; Halliday & Hasan, 1976; Biber & Gray, 2010; Markey et al., 2024). | Keep one clear job per sentence: unpack stacked modifiers into post-modifying clauses, move parenthetical lists into a follow-up sentence using explicit noun repetition, and end enumeration sentences cleanly before starting a new point. |

## `PRAG` Family: Pragmatics and Polite Register

Philippine professional discourse balances interpersonal courtesy with clean modern register consistency (Gonzalez, 1983; Bautista, 2000; Gustilo et al., 2018/2019; Borlongan, 2022).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `PRAG001` | Overly Blunt or Brusque Directive | Dismissive Western directives such as `Obviously,`, `Just do`, `Simply run`, and `you failed to`. | Soften into constructive, courteous PhEng (`please`, `kindly`, `it appears that`). |
| `PRAG003` | Informal Contraction in Educated/Formal Register | Contractions such as `don't`, `can't`, `won't`, and `gonna` (`disabled` in `technical` and `terse`). | Expand contractions to full forms (`do not`, `cannot`) in formal and academic writing. |
| `PRAG004` | Abrupt Closing on Formal Correspondence or Advisory | Multi-paragraph formal correspondence ending without a courteous closing (`formal` profile only; accepts singular, plural, and official Philippine closings like `Please let us know...` and `Please be guided accordingly`). | Close concisely with a courteous formula (`Please let us know...`). |
| `PRAG005` | Politeness Pleonasm or Bureaucratic Archaism | Stacked courtesy (`kindly please`) and stiff clerical archaisms (`as per`, `herewith`, `aforementioned`, `duly noted`), while preserving `.gov.ph` formulas (`for your perusal`, `please be guided accordingly`). | Keep politeness crisp with one marker and use modern Standard PhEng phrasing. |

## `LEX` Family: ICE-PHI Lexical Norms, Grammar, Whitelist, and Statutory Standards

`pheng-compiler` distinguishes established Standard Philippine English features from grammatical errors (Gonzalez, 1983; Bautista, 2000; ICE-PHI, 2004; Bautista & Bolton, 2008; Borlongan, 2011, 2022; Salazar, 2015; eWAVE) and enforces Philippine statutory standards (RA 10535; BP Blg. 8).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `LEX002` | Uncontextualized US Units or Timezone | Per-sentence US timezones (`EST`, `PST`, case-insensitive `AM`/`PM`) and imperial units (`Fahrenheit`, `°F`, `miles`, `mph`, `lbs`, `inches`, `gallons`) without `PHT`/`UTC+8` or metric equivalents. | Pair foreign units or timezones with Philippine equivalents (`PHT`, Celsius, km, kg). |
| `LEX003` | Stiff Corporate Wordiness | Bloated phrases (`utilize`, `at this point in time`, `as of the moment`, `in order to`, `avail yourself of`). | Prefer crisp equivalents (`use`, `currently`, `to`, or standard PhEng `avail of`). |
| `LEX004` | Non-Standard Grammatical Form | Forms such as `irregardless`, `could of`, `should of`, `alot`, and (`formal`/`academic`/`academic-intl`) `cope up with`. | Correct to educated Standard Philippine English forms. |
| `LEX005` | Uncountable Mass Noun Pluralization | Undisputed pluralized mass nouns (`equipments`, `informations`, `feedbacks`, `softwares`, `advices`, `evidences`); local `researches`/`trainings` are handled as advisory warnings in `ACAD005` (`academic-intl`). | Keep uncountable mass nouns singular (`equipment`, `information`, `feedback`, `software`). |
| `LEX006` | Non-Standard Prepositional Collocation | Divergent verb-preposition pairings (`result to`, `discuss about`, `mention about`, `emphasize on`, `comprise of`, verbal `request for`); official local `in behalf of` is handled as an advisory warning in `ACAD005` (`academic-intl`). | Use acrolectal pairings (`result in`, `discuss`, `emphasize`, `comprise`). |
| `LEX007` | Double-Marked Participle or Past Inflection | Double past/participle forms (`taken cared of`, `should had`, `did not went`, `full-pledged`). | Correct to standard verbal morphology (`taken care of`, `should have`, `did not go`, `full-fledged`). |
| `LEX008` | Transitive Verb Missing Obligatory Complement | Missing objects or prepositions (`assure that`, `avail the...`, `enable to`, bare `cannot afford.`, bare `Did you enjoy?`). | Supply obligatory complements (`assure you that`, `avail of the`, `enable users to`, `cannot afford it`). |
| `LEX009` | Partitive Number Agreement | Singular noun after `one of the` (`one of the main reason is...`); zero-article `majority of` is honored locally and flagged as an advisory warning in `ACAD003` (`academic-intl`). | Pluralize nouns after `one of the`. |

The lexical module explicitly whitelists researched ICE-PHI and official Philippine institutional expressions in `WHITELISTED_PHENG_FORMS` so they never trigger false positives in local profiles: `avail of`, `for a while`, `based from`, `fill up`, `in the meantime`, `for the meantime`, `kindly`, `for your reference`, `rest assured`, `please be advised`, `please be guided accordingly`, `for your perusal`, and `majority of`.

## `TENSE` Family: Temporal Aspect, Modality, Calques, and Information Structure

Grounded in contrastive Tagalog–English morphosyntax and World Englishes verb studies (Schachter & Otanes, 1972; Bautista, 2004; Dayag, 2004; Borlongan, 2011, 2022; Yao & Collins, 2012; Collins, Borlongan, & Yao, 2014).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `TENSE001` | Flattened Temporal / Aspectual Sequence | Three or more simple-tense verb chains across clauses without perfect aspect or temporal markers (`already`, `still`, `previously`). | Disambiguate completed versus ongoing states using perfect auxiliaries or temporal anchors. |
| `TENSE002` | Unmotivated Tense-Aspect Shift Across Clauses | Coordinate clauses shifting between past and present without subordination or a temporal anchor. | Align clause tenses or supply an explicit temporal frame (`earlier ... now`). |
| `TENSE003` | Awkward Evidential / Mirative Calque | Stacked hedges (`it is said that maybe`, `probably might`, `as what they say`) and unattributed hearsay (`some say that`, `they say that`) in formal/academic prose. | Use accountable PhEng evidentials (`reportedly`, `according to`, `it appears that`). |
| `TENSE004` | Malformed Literal Tagalog-to-English Calque | Literal transfers (`open the light`, `for a while only`, `can able to`, `although ..., but`, `because ..., so`). | Replace with idiomatic Standard Philippine English periphrasis. |
| `TENSE005` | Buried Contextual Anchor (Topic-Comment Structure) | Long sentences exceeding the profile word threshold that place `because`, `although`, `since`, `provided that`, or `given that` at the end. | Front the contextual, causal, or conditional frame before presenting the main clause. |
| `TENSE006` | Present Perfect with Past Anchor or Unanchored Pluperfect | Present perfect paired with definite past time (`has submitted yesterday`) and standalone unanchored pluperfect `had` used as a formal simple past. | Use simple past with definite past times and reserve `had` for events preceding another past anchor. |
| `TENSE007` | Unconditioned Modal `would` Over-Softening | Factual descriptions softened with unconditioned `would` (`This study would examine...`, `The algorithm would compute...`), while preserving polite `would appreciate`/`would like`. | Use direct present or future verbs for factual descriptions; reserve `would` for requests and conditionals. |
| `TENSE008` | Tagalog Enclitic Adverb Transfer | Double-scope `only ... only`, clause-final `wait only`, `is finish already`, `also ... as well`, and bare concessive `Even <clause>,`. | Use single-scope English adverbs and explicit `even though` / `even if`. |

## `ACAD` Family: Philippine Academic and Thesis Prose

Active exclusively in `academic` and `academic-intl`, codifying Philippine academic stance, informality taxonomy, local thesis conventions, mandative subjunctives, and international lexical clarity (Bautista, 1997; Mojica, 2005; Salazar, 2015; Borlongan, 2017, 2022; Hyland & Jiang, 2017; Gustilo et al., 2018/2019; Gamad et al., 2024).

| Code | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- |
| `ACAD001` | Uncalibrated Academic Over-Boosting | Dogmatic boosters such as `proves beyond doubt`, `undeniably proves`, and `100% confirms`. | Replace with calibrated hedges (`suggests`, `indicates`, `appears to`). |
| `ACAD002` | Informality Leakage in Academic/Thesis Prose | Full Gustilo / Hyland & Jiang informality markers: colloquial fillers (`a lot of`, `basically`, `huge`), sentence-initial `And`/`But`/`Or`, 2nd-person `you`/`your`, `etc.`/`and so on`, unattended `This + verb`, direct body questions, and `!`. | Replace with precise academic vocabulary, noun-headed clauses, and declarative statements. |
| `ACAD003` | Localized Philippine Thesis Lexicogrammar | `wherein`, `the researcher`, `the researchers`, and zero-article `majority of` (`disabled` in `academic`; advisory `warning` in `academic-intl`). | For international journals, revise to `in which`/`where`, `this study`/`we`, and `the majority of`. |
| `ACAD004` | Non-Subjunctive Mandative Drift | British `should`, indicative `-s`/`is`, and `does not` across verbal (`recommend`), adjectival (`essential`), and nominal (`requirement`) mandative triggers. | Use the American-aligned bare mandative subjunctive (`recommended that the unit adopt`, `essential that it be`). |
| `ACAD005` | Localized Philippine Lexical False Friends (`academic-intl`) | Local terms and copyediting variants (`masteral`, `take up [degree]`, `batchmate`, `celebrant`, `comfort room`, `fill up [form]`, `based from`, `in behalf of`, `researches`, `trainings`, `salvage`) (`disabled` in `academic`; advisory `warning` in `academic-intl`). | Revise to internationally transparent equivalents (`master's`, `pursue`, `fill out`, `based on`, `on behalf of`, `research`). |

## DepEd Curriculum Rules (`ORG001`, `COH001`, `LANG001`, `MECH001`–`MECH005`)

Grounded directly in DepEd K–12 LAMC, MATATAG (Grades 2–10), and Senior High School *Reading and Writing Skills* across all four composition pillars: Organization, Coherence and Cohesion, Language Use, and Mechanics.

| Code | DepEd Pillar | Title | What It Checks | Agent Directive |
| --- | --- | --- | --- | --- |
| `ORG001` | `organization` | Paragraph Unity and Controlling-Idea Drift | Long body paragraphs (`>= 4` sentences, `>= 60` words) whose closing sentence shares zero content lemmas with topic/prior sentences and lacks a transition or pronoun tie. | Move the unrelated closing point into its own paragraph or connect it explicitly to the topic noun. |
| `COH001` | `coherence_cohesion` | Unattended Demonstrative Reference | Sentence-initial bare `This`/`These`/`That + verb` lacking a shell noun (skipping spans already owned by `ACAD002` in academic profiles). | Pair sentence-initial `This`/`These`/`That` with an explicit head noun (`This finding shows...`). |
| `LANG001` | `language_use` | Uncalibrated Dogmatic Assertion | Sweeping absolutes (`undeniably proves`, `100% guarantees`, `everyone knows that`) blurring fact and opinion outside academic profiles. | Replace the sweeping absolute with grounded evidence or calibrated framing. |
| `MECH001` | `mechanics` | Comma Splice or Subordinator Fragment | Comma splices joining two independent clauses without a coordinator/semicolon, and standalone subordinate-clause fragments lacking a main clause. | Replace the comma splice with a period/semicolon/coordinator, or attach the fragment to a main clause. |
| `MECH002` | `mechanics` | Core Subject-Verb Agreement Error | Indisputable singular/plural mismatches across quantifiers, count nouns, `each`/`every`, and subject pronouns. | Match the finite verb number to its grammatical subject. |
| `MECH003` | `mechanics` | Dangling Participial Opener or Buried Main Verb | Inanimate-subject dangling participial openers and extreme non-proper-noun subject-verb separation (`>= 20` tokens). | Keep the subject and main verb close together and attach participial openers to human agents. |
| `MECH004` | `mechanics` | Faulty Grammatical Parallelism | Mixed `-ing` gerund and `to + verb` infinitive forms inside the same coordinated series. | Align all coordinated items in the series into the same grammatical form. |
| `MECH005` | `mechanics` | Unintroduced Non-Standard Acronym | Specialized 3–6 letter uppercase acronyms appearing in body prose without prior `Full Term (ACR)` expansion (protecting universal and Philippine acronyms). | Spell out specialized acronyms in `Full Name (ACR)` format on first mention. |
