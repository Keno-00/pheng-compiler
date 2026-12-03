# Linguistic Foundation of `pheng-compiler`

Standard Philippine English (PhEng) is an established, autonomous variety of English with its own grammatical, orthographic, and pragmatic norms (Llamzon, 1969; Kachru, 1985; Bautista, 2000). When AI assistants respond to Filipino readers without deterministic guidance, however, they commonly drift into two unhelpful extremes: either generic Anglo-American "AI prose" filled with synthetic stock metaphors, or patronizing Taglish code-switching. Accordingly, `pheng-compiler` codifies educated, acrolectal Standard Philippine English into deterministic rules so AI agents can verify their drafts before delivery.

## Standard Philippine English as an Outer Circle Variety

Within Kachru's (1985) Three Concentric Circles model, the Philippines is an Outer Circle society where English functions as an institutionalized language of government, law, higher education, and professional life. Llamzon (1969) first argued that a distinct standard variety—which he termed Standard Filipino English—had emerged among educated speakers in the country. Subsequent corpus-driven scholarship expanded and empirically documented this variety through the Philippine component of the International Corpus of English, or ICE-PHI (Bautista, Lising, & Dayag, 2004; Bautista & Bolton, 2008; Borlongan, 2022).

In addition, `pheng-compiler` enforces strictly monolingual Standard Philippine English rather than Taglish. While conversational Taglish is natural in informal speech, educated institutional and technical communication in the Philippines maintains pure English syntax and lexicon while preserving Filipino discourse poise, relational warmth, and explicit contextual anchoring.

## Orthography, Collocations, and the Feature–Error Boundary

A central question in World Englishes research is how to distinguish legitimate local innovations from basilectal errors (Gonzalez, 1983). Drawing on ICE-PHI evidence, Bautista (2000) has demonstrated that educated Philippine English still retains American-aligned spelling conventions alongside stable local collocations such as `avail of`, `based from`, `fill up`, `for a while`, `in the meantime`, and `for your reference`. Consequently, `pheng-compiler` explicitly whitelists those researched Philippine English usages in its lexical module while flagging British spelling drift (such as `colour` or `organise`) and non-standard forms (such as `irregardless` or `could of`).

Moreover, `pheng-compiler` guards against region-bound US and UK idioms (for example, `ballpark figure` or `across the pond`) as well as uncontextualized US units and timezones. Because Philippine readers operate in Philippine Standard Time (`PHT`, `UTC+8`) and metric measurements, clear advisory prose pairs foreign references with local equivalents whenever practical.

## Contrastive Morphosyntax: Aspect, Evidentiality, and Information Structure

Much of the distinct rhythm of educated Philippine English stems from structural transfer from Philippine languages, particularly Tagalog (Schachter & Otanes, 1972). Rather than prioritizing absolute tense alone, Filipino verbal morphology foregrounds aspectual distinctions: completed action (`na`), ongoing or incomplete action (`pa`), and recently completed action (`katatapos`). When an English draft strings together bare simple verbs across multiple clauses without temporal or aspectual anchoring, it flattens event states that Filipino information structure expects to remain explicit. Similarly, Bautista (2004) documented how Philippine English uses modal and periphrastic verbs in systematic ways that diverge from Inner Circle patterns.

Furthermore, Filipino enclitic particles encode rich evidential and mirative meanings—such as hearsay (`daw`, `raw`), sudden realization (`pala`), epistemic uncertainty (`yata`), and provisional sequencing (`muna`). In Strictly Standard Philippine English, an agent must render those nuances through crisp periphrasis (`reportedly`, `as it turns out`, `it appears that`, `for the meantime`) rather than inserting Tagalog particles or producing literal calques like `open the computer` or `for a while only`.

Finally, Filipino syntax frequently fronts topic, cause, and condition before presenting the comment or main request (Schachter & Otanes, 1972). Long English sentences that bury a causal or conditional clause (`because`, `provided that`, `given that`) at the very end force the reader to re-parse the entire claim. For that reason, `pheng-compiler` encourages topic-comment fronting on complex sentences so contextual framing comes first.

## Discourse Framing and Polite Register

Philippine professional and advisory communication values face-saving courtesy, measured transitions, and clear structural signposting (Gonzalez, 1983; Bautista, 2000). Abrupt bare imperatives at the start of an explanation or brusque Western directives (such as `Obviously,` or `You failed to`) violate interpersonal expectations in educated Philippine English. At the same time, overly ornate Western LLM templates that rely on repetitive binary contrasts, excessive em-dashes, and bloated bullet lists currently undermine natural clarity. By combining anti-cliché rules with discourse and pragmatic checks, `pheng-compiler` guides AI prose toward grounded, respectful, and authoritative Standard Philippine English.
