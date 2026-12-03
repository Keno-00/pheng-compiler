# References and Linguistic Cross-Reference

The rule families, whitelists, and morphosyntactic heuristics in `pheng-compiler` draw on established World Englishes scholarship, corpus linguistics, Tagalog reference grammar, and open agent-tooling specifications. Accordingly, this page compiles the primary sources cited throughout the repository and maps each work to the compiler components it informs.

## Cross-Reference Matrix

| Reference | Primary Contribution to `pheng-compiler` | Rule Families / Modules Grounded |
| --- | --- | --- |
| Llamzon (1969) | Established the concept of an educated, acrolectal Standard Filipino English variety. | `PUR`, `LEX`, `profiles.py` |
| Schachter & Otanes (1972) | Detailed Tagalog verbal aspect, enclitic particles, and topic-comment information structure. | `TENSE`, `PUR001`, `syntax.py` |
| Gonzalez (1983) | Formulated criteria separating stabilized Philippine English features from learners' errors. | `LEX004`, `DISC`, `PRAG` |
| Kachru (1985) | Positioned Philippine English within the institutionalized Outer Circle framework. | `AI`, `PUR`, `LEX` |
| Bautista (2000) | Documented Standard Philippine English grammar, orthography, and discourse collocations. | `AI003`, `LEX003`, `LEX004`, `DISC` |
| Bautista (2004) | Analyzed systematic modal and periphrastic verb patterns in Philippine English. | `TENSE001`, `TENSE002`, `TENSE003` |
| Bautista, Lising, & Dayag (2004) | Provided the ICE-PHI empirical corpus of educated written and spoken Philippine English. | `AI003`, `LEX` (`WHITELISTED_PHENG_FORMS`), `PRAG003` |
| Bautista & Bolton (2008) | Synthesized linguistic, historical, and stylistic perspectives on Philippine English. | `PUR`, `PRAG`, `LEX` |
| Borlongan (2022) | Updated structural, pragmatic, and sociolinguistic profiles of Philippine English. | `PRAG`, `DISC`, `profiles.py` |
| Model Context Protocol Specification (2024–2025) | Defined JSON-RPC 2.0 `stdio` transport and tool-calling schemas for agent integration. | `mcp_server.py`, `cli.py` |

## Annotated Bibliography

### World Englishes and Philippine English Scholarship

1. **Llamzon, T. A. (1969).** *Standard Filipino English*. Quezon City: Ateneo de Manila University Press.
   Foundational monograph arguing that educated Filipino speakers had already developed a recognizable, autonomous standard variety of English. Its distinction between educated acrolectal usage and colloquial transfer informs the monolingual target of `pheng-compiler`.

2. **Gonzalez, A. (1983).** "When does an error become a feature of Philippine English?" In R. B. Noss (Ed.), *Varieties of English in Southeast Asia* (pp. 150–172). Singapore: `SEAMEO Regional Language Centre`.
   Provides the analytical boundary separating stabilized, widely accepted Philippine English innovations from basilectal errors. Moreover, this distinction directly guides `LEX004` and the curated ICE-PHI whitelist.

3. **Kachru, B. B. (1985).** "Standards, codification and sociolinguistic realism: The English language in the outer circle." In R. Quirk & H. G. Widdowson (Eds.), *English in the World: Teaching and Learning the Languages and Literatures* (pp. 11–30). Cambridge: Cambridge University Press.
   Establishes the Outer Circle theoretical model in which institutionalized post-colonial varieties develop internal norms rather than deferring exclusively to British or American stylistic templates.

4. **Bautista, M. L. S. (2000).** *Defining Standard Philippine English: Its Status and Grammatical Features*. Manila: De La Salle University Press.
   Core empirical description of educated Philippine English grammar, prepositional collocations, and American-aligned spelling conventions. It underpins `AI003`, `LEX003`, `LEX004`, and `WHITELISTED_PHENG_FORMS`.

5. **Bautista, M. L. S. (2004).** "The verb in Philippine English: A preliminary analysis of modal *would*." *World Englishes*, 23(1), 113–128.
   Examines verb-phrase modality and periphrastic patterns in Philippine English prose, informing the aspectual and temporal rules in the `TENSE` family (`TENSE001`–`TENSE003`).

6. **Bautista, M. L. S., Lising, J. L., & Dayag, D. T. (2004).** *The International Corpus of English – Philippines (ICE-PHI)*. Manila: De La Salle University.
   Primary balanced corpus of educated written and spoken Philippine English. In addition, ICE-PHI register distributions guide `PRAG003`, `DISC003`, and the separation between formal and general profiles.

7. **Bautista, M. L. S., & Bolton, K. (Eds.). (2008).** *Philippine English: Linguistic and Literary Perspectives*. Hong Kong: Hong Kong University Press.
   This edited collection brings together foundational research covering Philippine English phonology, syntax, lexicon, and register variation across academic, journalistic, and professional contexts.

8. **Borlongan, A. M. (Ed.). (2022).** *Philippine English: Development, Structure, and Sociology of English in the Philippines*. London & New York: Routledge.
   Contemporary handbook synthesizing recent corpus and sociolinguistic research on Philippine English, supporting the register tuning across `general`, `formal`, `technical`, and `academic` profiles.

### Contrastive Tagalog Grammar

9. **Schachter, P., & Otanes, F. T. (1972).** *Tagalog Reference Grammar*. Berkeley: University of California Press.
   Authoritative reference on Tagalog aspectual morphology, enclitic evidential and mirative particles (`daw`, `raw`, `pala`, `yata`, `muna`, `na`, `pa`), and topic-comment clause structure. Consequently, it provides the contrastive basis for `PUR001` and `TENSE001`–`TENSE005`.

### Agent Protocol Specification

10. **Model Context Protocol (MCP) Specification (2024–2025).** JSON-RPC 2.0 `stdio` transport, capability negotiation (`initialize`, `tools/list`, `tools/call`), and structured tool output conventions. Defines the wire protocol implemented in `src/pheng_compiler/mcp_server.py`.
