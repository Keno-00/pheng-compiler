# References and Linguistic Cross-Reference

Every rule in `pheng-compiler` is required by `RuleRegistry.register()` to declare verifiable scholarly, corpus, or statutory citations. In addition, the compiler enforces `PhEng > AI-Slop` precedence: peer-reviewed Philippine English findings always override empirical AI-slop heuristics whenever the two conflict.

## Cross-Reference Matrix

| Reference | Primary Contribution to `pheng-compiler` | Rule Families / Modules Grounded |
| --- | --- | --- |
| Llamzon (1969) | Established the concept of an educated, acrolectal Standard Filipino English variety. | `PUR001`, `PUR002`, `profiles.py` |
| Schachter & Otanes (1972) | Detailed Tagalog verbal aspect, enclitic particles, and topic-comment information structure. | `TENSE001`–`TENSE005`, `PUR001`, `syntax.py` |
| Batas Pambansa Blg. 8 (1978) | Established the metric system as the official standard of weights and measures in the Philippines. | `LEX002` |
| Gonzalez (1983) | Formulated criteria separating stabilized Philippine English features from learners' errors. | `DISC001`, `PRAG001`, `PRAG004`, `LEX003`, `LEX004` |
| Kachru (1985) | Positioned Philippine English within the institutionalized Outer Circle framework. | Core architecture, `docs/linguistic-foundation.md` |
| Bautista (2000) | Documented Standard Philippine English grammar, orthography, and discourse collocations. | `AI003`, `DISC001`, `PRAG001`, `PRAG004`, `LEX003`, `LEX004`, `ACAD004` |
| Bautista (2004) | Analyzed systematic modal and periphrastic verb patterns in Philippine English. | `TENSE001`–`TENSE005` |
| Bautista, Lising, & Dayag (2004) | Provided the ICE-PHI empirical corpus of educated written and spoken Philippine English. | `AI003`, `DISC003`, `PRAG003`, `LEX003`, `LEX004`, `ACAD002`–`ACAD004` |
| Mojica (2005) | Investigated hedges and boosters displaying commitment and detachment in Philippine academic papers. | `ACAD001` |
| Bautista & Bolton (2008) | Synthesized linguistic, historical, and stylistic perspectives on Philippine English. | `PUR001`–`PUR003` |
| Republic Act No. 10535 (2013) | Established Philippine Standard Time (`PHT`, `UTC+8`) across Philippine institutions. | `LEX002` |
| Borlongan (2017) | Documented localized genre conventions and self-reference in Philippine dissertation writing. | `ACAD003` |
| Gustilo et al. (2018/2019) | Analyzed rhetorical moves and informality markers in Philippine English undergraduate theses. | `PRAG003`, `ACAD002` |
| Gustilo et al. (2021) | Mapped metadiscourse markers across rhetorical moves in research article abstracts. | `AI001` (PhEng frame marker precedence) |
| Borlongan (2022) | Updated structural, pragmatic, and grammatical profiles of Philippine English. | `TENSE001`–`TENSE005`, `ACAD003`, `ACAD004`, `profiles.py` |
| Gamad et al. (2024) | Compared interactive transitions and hedges in Philippine English vs. American and Chinese research articles. | `AI001` (precedence), `DISC003`, `DISC005`, `ACAD001` |
| Model Context Protocol Specification (2024–2025) | Defined JSON-RPC 2.0 `stdio` transport and tool-calling schemas for agent integration. | `mcp_server.py`, `cli.py` |
| Paech et al. (2026) | Quantified RLHF-induced repetitive lexical tics in LLM outputs (`ICLR 2026`). | `AI001` |
| Shaib et al. (2026) | Established a formal taxonomy for AI slop including lists-as-responses and rigid scaffolding (`COLM 2026`). | `AI001`, `AI002`, `DISC004` |
| Dense and Disconnected (2026) | Analyzed sedimented rhetorical contrast scaffolding and disconnected sentence patterns across parallel LLM and human corpora. | `AI002`, `DISC005` |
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
    Compares metadiscourse markers across Philippine English, American English, and Chinese English research articles, grounding `DISC003` and `ACAD001`.

### Contrastive Tagalog Grammar and Statutory Standards

14. **Schachter, P., & Otanes, F. T. (1972).** *Tagalog Reference Grammar*. Berkeley: University of California Press.
    Authoritative reference on Tagalog aspectual morphology, enclitic evidential/mirative particles, and topic-comment clause structure (`PUR001`, `TENSE001`–`TENSE005`).

15. **Batas Pambansa Blg. 8 (1978).** *An Act Defining the Metric System and Its Units, Providing for Its Implementation and for Other Purposes*. Republic of the Philippines.
    Establishes metric units nationwide, grounding `LEX002`.

16. **Republic Act No. 10535 (2013).** *The Philippine Standard Time (PST) Act of 2013*. Congress of the Philippines.
    Mandates Philippine Standard Time (`PHT`, `UTC+8`) across Philippine institutions, grounding `LEX002`.

### Empirical AI-Slop Detection (2025–2026) and Agent Tooling

17. **Paech et al. (2026).** *Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models*. International Conference on Learning Representations (ICLR 2026).
    Quantifies RLHF-driven lexical overrepresentation in LLM outputs relative to human baselines, grounding `AI001`.

18. **Shaib et al. (2026).** *Measuring AI 'Slop' in Text*. Conference on Language Modeling (COLM 2026).
    Establishes an empirical taxonomy for AI slop including excessive lists-as-responses (`DISC004`) and repetitive rhetorical scaffolding (`AI001`, `AI002`).

19. **Dense and Disconnected: Analyzing the Sedimented Style of ChatGPT-Generated Text at Scale (2026).**
    Biber-style multi-dimensional comparison of GPT-4o and Llama 3 corpora against parallel human prose, documenting rigid rhetorical contrast scaffolding (`AI002`).

20. **Park, Jeong, & Kim (2026).** Empirical study on English editing and AI detector false positives against non-native academic writing. *Empirical Methods in Natural Language Processing (EMNLP 2026)*.
    Demonstrates why Outer Circle and non-native academic prose must never be judged by naive AI-detector heuristics, underpinning `PhEng > AI-Slop` precedence and `PUR003`.

21. **Model Context Protocol (MCP) Specification (2024–2025).** JSON-RPC 2.0 `stdio` transport and structured tool-calling conventions implemented in `src/pheng_compiler/mcp_server.py`.
