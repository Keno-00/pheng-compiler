# References and Linguistic Cross-Reference

Every rule in `pheng-compiler` is required by `RuleRegistry.register()` to declare verifiable scholarly, corpus, or statutory citations. In addition, the compiler enforces `PhEng > AI-Slop` precedence: peer-reviewed Philippine English findings always override empirical AI-slop heuristics whenever the two conflict.

## Cross-Reference Matrix

| Reference | Primary Contribution to `pheng-compiler` | Rule Families / Modules Grounded |
| --- | --- | --- |
| Llamzon (1969) | Established the concept of an educated, acrolectal Standard Filipino English variety. | `PUR001`, `PUR002`, `profiles.py` |
| Schachter & Otanes (1972) | Detailed Tagalog verbal aspect, enclitic particles, and topic-comment information structure. | `TENSE001`–`TENSE005`, `PUR001`, `syntax.py` |
| Halliday & Hasan (1976) | Established the lexical cohesion framework (reiteration, reference, conjunctions) underlying unpacked sentence-to-sentence clarity. | `DISC003`, `DISC009`, `rejuicer.py` |
| Batas Pambansa Blg. 8 (1978) | Established the metric system as the official standard of weights and measures in the Philippines. | `LEX002` |
| Gonzalez (1983) | Formulated criteria separating stabilized Philippine English features from learners' errors. | `DISC001`, `PRAG001`, `PRAG004`, `LEX003`, `LEX004` |
| Kachru (1985) | Positioned Philippine English within the institutionalized Outer Circle framework. | Core architecture, `docs/linguistic-foundation.md` |
| Bautista (1997) | Cataloged the distinct lexicon and semantic shifts of Philippine English. | `ACAD005` |
| Bautista (2000) | Documented Standard Philippine English grammar, orthography, prepositions, mass nouns, transitivity, and discourse collocations. | `AI003`, `DISC001`, `PRAG001`, `PRAG004`, `PRAG005`, `LEX003`–`LEX009`, `TENSE008`, `ACAD004` |
| Bautista (2004) | Analyzed systematic modal `would` and periphrastic verb patterns in Philippine English prose. | `TENSE001`–`TENSE005`, `TENSE007` |
| Dayag (2004) | Investigated evidentiality and quotative attribution in Philippine English and Filipino newspaper editorials. | `TENSE003` |
| Bautista, Lising, & Dayag (2004) | Provided the ICE-PHI empirical corpus of educated written and spoken Philippine English. | `AI003`, `DISC003`, `PRAG003`, `LEX003`–`LEX009`, `TENSE006`, `TENSE007`, `ACAD002`–`ACAD004` |
| Hyland (2005) | Defined the interactive metadiscourse taxonomy (logical transitions, frame markers, endophorics, hedges) governing explicit cause-and-effect pacing. | `DISC003`, `DISC006`, `DISC008`, `AI007` |
| Mojica (2005) | Investigated hedges and boosters displaying commitment and detachment in Philippine academic papers. | `ACAD001` |
| Bautista & Bolton (2008) | Synthesized linguistic, historical, grammatical, and stylistic perspectives on Philippine English. | `PUR001`–`PUR003`, `LEX006`, `LEX008`, `LEX009` |
| Biber & Gray (2010) | Demonstrated that Inner-Circle academic writing relies on phrasal/pre-nominal compression rather than clausal elaboration. | `DISC009`, `AI007`, `voice_model.py`, `rejuicer.py` |
| Borlongan (2011) | Detailed Philippine English verbal grammar, perfect-preterit alternation, and participle morphology. | `LEX007`, `TENSE006` |
| Yao & Collins (2012) | Analyzed present perfect vs. preterit distribution across World Englishes including ICE-PHI. | `TENSE006` |
| Republic Act No. 10535 (2013) | Established Philippine Standard Time (`PHT`, `UTC+8`) across Philippine institutions. | `LEX002` |
| Collins, Borlongan, & Yao (2014) | Tracked diachronic shifts in central modals (`would`, `should`, `must`, `shall`) in Philippine English. | `TENSE007`, `ACAD004` |
| Martin (2014) | Proposed the "circles within circles" framework of Philippine English and analyzed local clarity vs. Inner-Circle gatekeeping. | `DISC009`, `rejuicer.py`, `docs/linguistic-foundation.md` |
| Salazar (2015) | Documented Philippine English lexicographical codification and OED updates. | `LEX005`, `LEX007`, `ACAD005` |
| Department of Education (DepEd) (2016/2023) | K to 12 LAMC and MATATAG English Curriculum Guides (Grades 1–10), SHS *Reading and Writing Skills*, *Oral Communication in Context*, *Practical Research 1 & 2*, and *EAPP*. | All 51 rules (`deped_pillar`, `deped_competency`, `deped_goal`), `ORG001`, `COH001`, `LANG001`, `MECH001`–`MECH005`, `blueprints.py`, `rejuicer.py`, `voice_model.py`, `evaluator.py` |
| Commission on Higher Education (CHED) (2013) & Madrunio & Martin (2018) | CMO No. 20, s. 2013 (*Purposive Communication*) operationalizing World Englishes and plurilinguistic register competence across Philippine higher education. | `profiles.py`, `blueprints.py`, `ACAD003`, `ACAD005`, `docs/linguistic-foundation.md` |
| Joos (1968) & Canale & Swain (1980) | *The Five Clocks* speech-style continuum (*Frozen, Formal, Consultative, Casual, Intimate*) and four-part communicative competence taught in DepEd SHS Oral Communication. | `models.py`, `profiles.py`, `blueprints.py`, `PRAG001`–`PRAG005`, `PUR001`–`PUR003` |
| Borlongan (2017) | Documented localized genre conventions and self-reference in Philippine dissertation writing. | `ACAD003` |
| Hyland & Jiang (2017) | Codified academic informality markers (initial coordinators, 2nd-person pronouns, listing enders, contractions). | `DISC006`, `ACAD002` |
| Gustilo et al. (2018/2019) | Analyzed rhetorical moves and informality markers in Philippine English undergraduate theses. | `DISC006`, `PRAG003`, `ACAD002` |
| Borlongan & Lim (2020) | Compiled the Philippine English morphosyntactic profile in the Electronic World Atlas of Varieties of English (eWAVE 3.0). | `LEX009` |
| Gustilo et al. (2021) | Mapped metadiscourse markers across rhetorical moves in research article abstracts. | `AI001` (PhEng frame marker precedence) |
| Borlongan (2022) | Updated structural, pragmatic, and grammatical profiles of Philippine English. | `PRAG005`, `LEX005`–`LEX007`, `TENSE001`–`TENSE008`, `ACAD003`–`ACAD005`, `profiles.py` |
| Gamad et al. (2024) | Compared interactive transitions and hedges in Philippine English vs. American and Chinese research articles, showing high density of explicit causal/consequence transitions in PhEng. | `AI001` (precedence), `AI007`, `DISC003`, `DISC005`, `DISC006`, `DISC008`, `ACAD001` |
| Markey, Brown, Laudenbach, & Kohler (2024) | Biber-style multi-dimensional analysis (*Written Communication*, 41(4)) showing ChatGPT overproduces compressed participial/reduced trailing clauses and disconnected rhetorical scaffolding. | `AI002`, `AI004`, `AI005`, `AI007`, `DISC005`, `DISC007`, `DISC008` |
| Model Context Protocol Specification (2024–2025) | Defined JSON-RPC 2.0 `stdio` transport and tool-calling schemas for agent integration. | `mcp_server.py`, `cli.py` |
| Paech et al. (2026) | Quantified RLHF-induced repetitive lexical tics in LLM outputs (`ICLR 2026`). | `AI001`, `AI005`, `AI006`, `AI007` |
| Shaib et al. (2026) | Established a formal taxonomy for AI slop including lists-as-responses and rigid scaffolding (`COLM 2026`). | `AI001`, `AI002`, `AI004`–`AI007`, `DISC004`, `DISC008` |
| Park, Jeong, & Kim (2026) | Demonstrated AI-detector bias against Outer Circle/non-native English editing (`EMNLP 2026`). | `PUR003`, `PhEng > AI-Slop` precedence |

## Annotated Bibliography

### World Englishes, ICE-PHI, and Philippine Academic Linguistics

1. **Llamzon, T. A. (1969).** *Standard Filipino English*. Quezon City: Ateneo de Manila University Press.
   Foundational monograph arguing that educated Filipino speakers had already developed a recognizable, autonomous standard variety of English.

2. **Gonzalez, A. (1983).** "When does an error become a feature of Philippine English?" In R. B. Noss (Ed.), *Varieties of English in Southeast Asia* (pp. 150–172). Singapore: `SEAMEO Regional Language Centre`.
   Provides the analytical boundary separating stabilized Philippine English innovations from basilectal errors, directly grounding `LEX004` and the ICE-PHI whitelist.

3. **Kachru, B. B. (1985).** "Standards, codification and sociolinguistic realism: The English language in the outer circle." In R. Quirk & H. G. Widdowson (Eds.), *English in the World: Teaching and Learning the Languages and Literatures* (pp. 11–30). Cambridge: Cambridge University Press.
   Establishes the Outer Circle theoretical framework in which institutionalized varieties develop internal endonormative standards.

4. **Bautista, M. L. S. (2000).** *Defining Standard Philippine English: Its Status and Grammatical Features*. Manila: De La Salle University Press.
   Core empirical description of educated Philippine English grammar, American-aligned orthography, mandative usage, and formal discourse conventions.

5. **Bautista, M. L. S. (2004).** "The verb in Philippine English: A preliminary analysis of modal *would*." *World Englishes*, 23(1), 113–128.
   Examines verb-phrase modality and periphrastic patterns in Philippine English prose, informing the aspectual and temporal rules (`TENSE001`–`TENSE005`).

6. **Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004).** *The International Corpus of English – Philippines (ICE-PHI)*. Manila: De La Salle University.
   Primary one-million-word balanced corpus of educated written and spoken Philippine English, grounding register boundaries, mandative subjunctives, and `WHITELISTED_PHENG_FORMS`.

7. **Mojica, L. A. (2005).** *Filipino authors' ways of showing detachment/commitment in their English academic papers*. Manila: Linguistic Society of the Philippines.
   Investigates how Filipino scholars deploy hedges and boosters across academic disciplines and paper sections, directly grounding `ACAD001`.

8. **Bautista, M. L. S., & Bolton, K. (Eds.). (2008).** *Philippine English: Linguistic and Literary Perspectives*. Hong Kong: Hong Kong University Press.
   This edited collection brings together foundational research covering Philippine English phonology, syntax, lexicon, and register boundaries.

9. **Borlongan, A. M. (2017).** "Dissertation Acknowledgements in Philippine English." *Komaba Journal of English Education*.
   Analyzes genre nativization and localized self-reference conventions in Philippine doctoral dissertations, informing the `academic` versus `academic-intl` split in `ACAD003`.

10. **Gustilo, L., Capacete, M. P. A., Alonzo, A., et al. (2018/2019).** *An Analysis of Move-strategy Structure and Functions of Informality in Philippine English Undergraduate Theses: Implications for Teaching Academic Writing*.
    Corpus-linguistic investigation of rhetorical moves and informality leakage in Philippine undergraduate theses, directly grounding `PRAG003` and `ACAD002`.

11. **Gustilo, L., Comillo, M. I., Valle, A., & Comillo, R. III (2021).** "Managing Readers' Impressions of Research Article Abstracts Through Metadiscourse." *Indonesian Journal of Applied Linguistics*.
    Documents how Filipino academic writers deploy interactive frame markers across abstract moves, informing `AI001` exclusion rules.

12. **Borlongan, A. M. (Ed.). (2022).** *Philippine English: Development, Structure, and Sociology of English in the Philippines*. London & New York: Routledge.
    Contemporary handbook synthesizing corpus and sociolinguistic findings on Philippine English verbs, mandative subjunctives, and register variation.

13. **Gamad, J. B., Gustilo, L. E., Dimaculangan, N. G., & Dumanig, F. P. (2024).** "Transitions and Hedges: the Preferred Metadiscourse Markers in Research Articles across English Varieties and Disciplines." *BRU ELT Journal*.
    Compares metadiscourse markers across Philippine English, American English, and Chinese English research articles, grounding `DISC003`, `DISC006`, and `ACAD001`.

14. **Bautista, M. L. S. (1997).** "The lexicon of Philippine English." In M. L. S. Bautista (Ed.), *English is an Asian Language: The Philippine Context*. Macquarie Library.
    Maps localized Philippine English vocabulary and semantic shifts, grounding `ACAD005`.

15. **Dayag, D. T. (2004).** "Evidentiality in Philippine English and Filipino newspaper editorials." *Philippine Journal of Linguistics*, 35(2), 91–111.
    Documents inferential and quotative evidential norms in Philippine English editorial prose, grounding `TENSE003`.

16. **Borlongan, A. M. (2011).** *A Grammar of the Verb in Philippine English*. Manila: De La Salle University.
    Comprehensive ICE-PHI description of Philippine English verb morphology, tense-aspect distribution, and participle forms, grounding `LEX007` and `TENSE006`.

17. **Yao, X., & Collins, P. (2012).** "The present perfect in World Englishes." *World Englishes*, 31(3), 386–403.
    Comparative corpus investigation of present perfect versus simple past alternation across ten English varieties including ICE-PHI, grounding `TENSE006`.

18. **Collins, P., Borlongan, A. M., & Yao, X. (2014).** "Modality in Philippine English: A diachronic study." *Journal of English Linguistics*, 42(1), 68–88.
    Tracks central modal and quasi-modal usage from Phil-Brown to ICE-PHI, grounding `TENSE007` and `ACAD004`.

19. **Salazar, D. (2015).** *Philippine English in the Oxford English Dictionary*. OED World English Updates.
    Documents the global lexicographical codification of Philippine English vocabulary and usage norms, grounding `LEX005`, `LEX007`, and `ACAD005`.

20. **Hyland, K., & Jiang, F. (2017).** "Is academic writing becoming more informal?" *English for Specific Purposes*, 45, 40–51.
    Adapts Chang & Swales' (1999) informality taxonomy covering sentence-initial conjunctions, second-person pronouns, listing enders, contractions, and direct questions. This taxonomy directly grounds `DISC006` and `ACAD002`.

21. **Borlongan, A. M., & Lim, J. H. (2020).** *Philippine English profile*. In B. Kortmann, K. Lunkenheimer, & K. Ehret (Eds.), *The Electronic World Atlas of Varieties of English (eWAVE 3.0)*.
    Catalogs pervasive and intermediate morphosyntactic features of Philippine English including article and partitive variation, grounding `LEX009`.

22. **Hyland, K. (2005).** *Metadiscourse: Exploring Interaction in Writing*. London & New York: Continuum.
    Foundational metadiscourse framework classifying interactive transitions such as *therefore*, *thus*, *consequently*, and *however* that pace cause-and-effect arguments across sentence boundaries. That taxonomy grounds `DISC003`, `DISC006`, `DISC008`, and `AI007`.

23. **Halliday, M. A. K., & Hasan, R. (1976).** *Cohesion in English*. London: Longman.
    Foundational taxonomy of grammatical and lexical cohesion (explicit noun reiteration, reference, and conjunctive ties) grounding unpacked Philippine English sentence clarity (`DISC009`, `rejuicer.py`).

24. **Biber, D., & Gray, B. (2010).** "Challenging stereotypes about academic writing: Complexity, elaboration, explicitness." *Journal of English for Academic Purposes*, 9(1), 2–20.
    Corpus proof that Inner-Circle academic writing compresses clauses into dense pre-modified noun phrases, grounding `DISC009` and `voice_model.py` nominal compression detection.

25. **Martin, I. P. (2014).** "Philippine English revisited." *World Englishes*, 33(1), 50–59.
    Articulates the "circles within circles" sociolinguistic model of Philippine English and clarifies the tension between local pedagogical clarity and Inner-Circle proficiency rubrics (`DISC009`, `rejuicer.py`).

26. **Department of Education (DepEd) (2016/2023).** *K to 12 and MATATAG English Curriculum Guides (Grades 1–10)* and *Senior High School Core Curriculum: Reading and Writing Skills*. Pasig City: Republic of the Philippines.
    Foundational Philippine English pedagogical standard establishing `S-TV-DO`/`S-LV-C` sentence clarity, paragraph unity ("one idea"), five expository text structures, job-tagged transition signals, and the four properties of a well-written text across all profiles (`DISC009`, `rejuicer.py`, `voice_model.py`).

### Contrastive Tagalog Grammar and Statutory Standards

27. **Schachter, P., & Otanes, F. T. (1972).** *Tagalog Reference Grammar*. Berkeley: University of California Press.
    Authoritative reference on Tagalog aspectual morphology, enclitic evidential/mirative particles, and topic-comment clause structure (`PUR001`, `DISC006`, `TENSE001`–`TENSE008`).

28. **Batas Pambansa Blg. 8 (1978).** *An Act Defining the Metric System and Its Units, Providing for Its Implementation and for Other Purposes*. Republic of the Philippines.
    Establishes metric units nationwide, grounding `LEX002`.

29. **Republic Act No. 10535 (2013).** *The Philippine Standard Time (PST) Act of 2013*. Congress of the Philippines.
    Mandates Philippine Standard Time (`PHT`, `UTC+8`) across Philippine institutions, grounding `LEX002`.

### Empirical AI-Slop Detection (2025–2026) and Agent Tooling

30. **Paech et al. (2026).** *Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models*. International Conference on Learning Representations (ICLR 2026).
    Quantifies RLHF-driven lexical overrepresentation in LLM outputs relative to human baselines, grounding `AI001`.

31. **Shaib et al. (2026).** *Measuring AI 'Slop' in Text*. Conference on Language Modeling (COLM 2026).
    Establishes an empirical taxonomy for AI slop including excessive lists-as-responses (`DISC004`) and repetitive rhetorical scaffolding (`AI001`, `AI002`).

32. **Markey, B., Brown, D. W., Laudenbach, M., & Kohler, A. (2024).** "Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale." *Written Communication*, 41(4).
    Biber-style multi-dimensional corpus comparison (`pseudobibeR`) showing that ChatGPT overproduces compressed non-finite/`-ing` participial clauses and dense pre-nominal stacking alongside repetitive rhetorical scaffolding, grounding `AI002`, `AI004`, `AI005`, `AI007`, `DISC005`, `DISC007`, `DISC008`, and `DISC009`.

33. **Park, Jeong, & Kim (2026).** Empirical study on English editing and AI detector false positives against non-native academic writing. *Empirical Methods in Natural Language Processing (EMNLP 2026)*.
    Demonstrates why Outer Circle and non-native academic prose must never be judged by naive AI-detector heuristics, underpinning `PhEng > AI-Slop` precedence and `PUR003`.

35. **Commission on Higher Education (CHED) (2013).** *CHED Memorandum Order No. 20, Series of 2013: General Education Curriculum — Purposive Communication.* Quezon City: CHED; and **Madrunio, M. R., & Martin, I. P. (2018).** *Purposive Communication: Using English in Multilingual Contexts.* C & E Publishing.
36. **Joos, M. (1968).** *The Five Clocks.* New York: Harcourt, Brace & World; and **Canale, M., & Swain, M. (1980).** Theoretical bases of communicative approaches to second language teaching and testing. *Applied Linguistics*, 1(1), 1–47.
37. **Department of Education (DepEd) (2016/2020).** *Senior High School Core & Applied Track Curriculum Guides: Oral Communication in Context; Practical Research 1 & 2; English for Academic and Professional Purposes (EAPP).* Pasig City: DepEd.
