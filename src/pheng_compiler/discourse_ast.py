"""DepEd-native discourse graph primitives: lexical reiteration, paragraph unity, transition roles, and acronym tracking."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pheng_compiler.parser import ProseDocument, Sentence

_CONTENT_STOPWORDS: frozenset[str] = frozenset(
    {
        "about", "above", "across", "after", "afterward", "afterwards", "again", "against",
        "all", "almost", "alone", "along", "already", "also", "although", "always", "among",
        "and", "another", "any", "are", "around", "because", "been", "before", "being",
        "below", "between", "both", "but", "can", "could", "currently", "despite", "did",
        "does", "doing", "done", "during", "each", "either", "enough", "even", "ever",
        "every", "few", "first", "for", "from", "further", "furthermore", "generally",
        "given", "had", "has", "have", "having", "her", "here", "hers", "herself", "him",
        "himself", "his", "however", "into", "its", "itself", "just", "last", "less",
        "like", "likely", "made", "make", "makes", "many", "may", "meanwhile", "might",
        "more", "moreover", "most", "much", "must", "neither", "never", "next", "none",
        "nor", "not", "now", "often", "once", "only", "other", "others", "our", "ours",
        "out", "over", "overall", "own", "perhaps", "previously", "prior", "provided",
        "quite", "rather", "really", "recently", "regarding", "same", "second", "several",
        "shall", "she", "should", "since", "some", "soon", "specifically", "still", "such",
        "than", "that", "the", "their", "theirs", "them", "then", "there", "therefore",
        "these", "they", "third", "this", "those", "though", "through", "thus", "today",
        "together", "too", "toward", "under", "unless", "until", "upon", "used", "using",
        "very", "was", "well", "were", "what", "when", "whenever", "where", "whereas",
        "whether", "which", "while", "who", "whom", "whose", "why", "will", "with",
        "within", "without", "would", "yet", "your", "yours",
    }
)

_FIRST_OPENER_RE = re.compile(
    r"^(in\s+addition|on\s+the\s+other\s+hand|on\s+the\s+contrary|as\s+a\s+result|"
    r"for\s+example|for\s+instance|for\s+this\s+reason|in\s+contrast|in\s+conclusion|"
    r"in\s+summary|to\s+summarize|to\s+begin\s+with|[A-Za-z]+)\b",
    re.IGNORECASE,
)

_REPEAT_GUARD_MARKERS: frozenset[str] = frozenset(
    {
        "additionally",
        "in addition",
        "furthermore",
        "moreover",
        "however",
        "nevertheless",
        "consequently",
        "therefore",
        "thus",
        "accordingly",
        "meanwhile",
        "similarly",
        "specifically",
        "on the other hand",
        "as a result",
    }
)

_ACRONYM_RE = re.compile(r"\b([A-Z]{3,6})s?\b")
_UNIVERSAL_ACRONYMS: frozenset[str] = frozenset(
    {
        # Tech & web
        "API", "AST", "CLI", "CPU", "CSS", "CSV", "DNS", "DOM", "FTP", "GPU", "GUI",
        "HTML", "HTTP", "HTTPS", "IDE", "JSON", "JWT", "LLM", "LLMS", "MCP", "NLP",
        "ORM", "PDF", "RAM", "REST", "RLHF", "RPC", "SDK", "SQL", "SSD", "SSH",
        "TCP", "TLS", "UDP", "URL", "URI", "USB", "UTF", "UUID", "XML", "YAML",
        # Standards, timezones & international bodies
        "PHT", "PST", "PHST", "UTC", "GMT", "EST", "EDT", "CST", "CDT", "MST", "PDT",
        "USD", "PHP", "EUR", "JPY", "ISO", "IEEE", "ACM", "UNESCO", "OECD", "NATO",
        "ASEAN", "WHO", "UNICEF", "SDG", "SDGS",
        # Philippine education, government & academic corpus standards
        "DEPED", "CHED", "DOST", "NEDA", "BSP", "DOH", "DPWH", "DICT", "DTI", "DILG",
        "LGU", "LGUS", "OFW", "OFWS", "SME", "SMES", "NCR", "CAR", "BARMM",
        "STEM", "ABM", "HUMSS", "GAS", "TVL", "SHS", "JHS", "MELC", "MELCS", "SLM",
        "SLMS", "LAMC", "EAPP", "SOP", "RRL", "IMRAD", "GPA", "PSHS", "DLSU", "ADMU",
        "UST", "CPU", "UPD", "UPM", "UPLB", "PUP", "ICE", "PHI", "EWAVE", "OED",
        "SFT", "DPO", "GRPO", "RLVR", "POS", "MDR", "ANOVA", "SPSS", "APA", "MLA",
        # Rule family codes & headings
        "PUR", "DISC", "PRAG", "LEX", "TENSE", "ACAD", "ORG", "COH", "LANG", "MECH",
        "ROM", "ROMS", "CDROM", "ICT", "BPO", "SONA", "CEO", "CFO", "CTO", "COO",
        "COVID", "SARS", "HIV", "DNA", "RNA", "MRI", "LED", "LCD", "SIM", "ATM",
        "PIN", "FAQ", "PSA", "SSS", "GSIS", "PAGIBIG", "BIR", "SEC", "COMELEC",
    }
)


def _content_lemmas(sent: Sentence) -> set[str]:
    lemmas: set[str] = set()
    for tok in sent.tokens:
        low = tok.lower
        if not low or not low[0].isalpha() or len(low) < 4:
            continue
        if low in _CONTENT_STOPWORDS:
            continue
        stem = low
        if len(stem) > 5 and stem.endswith("ies"):
            stem = stem[:-3] + "y"
        elif len(stem) > 5 and stem.endswith(("ing", "ed")):
            stem = stem[:-3] if stem.endswith("ing") else stem[:-2]
        elif len(stem) > 4 and stem.endswith("s") and not stem.endswith(("ss", "us", "is")):
            stem = stem[:-1]
        if len(stem) >= 3:
            lemmas.add(stem)
    return lemmas


def _opener_key(sent: Sentence) -> str | None:
    m = _FIRST_OPENER_RE.match(sent.text.lstrip())
    if not m:
        return None
    norm = re.sub(r"\s+", " ", m.group(1).lower())
    return norm if norm in _REPEAT_GUARD_MARKERS else None


@dataclass(frozen=True, slots=True)
class DiscourseProfile:
    """Deterministic DepEd discourse cohesion, unity, and transition-role summary."""

    lexical_reiteration_ratio: float
    paragraph_unity_scores: tuple[float, ...]
    mean_paragraph_unity: float
    transition_roles: tuple[str, ...]
    transition_role_diversity: float
    duplicate_adjacent_transitions: tuple[tuple[int, int, str], ...]
    unintroduced_acronyms: tuple[tuple[int, int, str], ...]
    mean_sv_distance: float
    clause_structure_balance: float
    sentence_classes: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "lexical_reiteration_ratio": round(self.lexical_reiteration_ratio, 3),
            "mean_paragraph_unity": round(self.mean_paragraph_unity, 3),
            "transition_role_diversity": round(self.transition_role_diversity, 3),
            "duplicate_adjacent_transition_count": len(self.duplicate_adjacent_transitions),
            "unintroduced_acronym_count": len(self.unintroduced_acronyms),
            "mean_sv_distance": round(self.mean_sv_distance, 3),
            "clause_structure_balance": round(self.clause_structure_balance, 3),
            "sentence_classes": dict(self.sentence_classes),
        }


def analyze_discourse(doc: ProseDocument) -> DiscourseProfile:
    """Compute DepEd-native discourse structure, lexical reiteration, and transition metrics."""
    para_blocks = [b for b in doc.blocks if b.kind == "paragraph"]
    para_sents = [s for s in doc.sentences if doc.blocks[s.block_index].kind == "paragraph"]

    # 1. Adjacent-sentence lexical reiteration ratio within paragraphs (Halliday & Hasan, 1976).
    reit_pairs = 0
    reit_hits = 0
    unity_scores: list[float] = []
    duplicate_transitions: list[tuple[int, int, str]] = []

    for block in para_blocks:
        sents = block.sentences
        if len(sents) < 2:
            continue
        lemma_sets = [_content_lemmas(s) for s in sents]
        topic_lemmas = lemma_sets[0]
        unified = 0

        for idx in range(1, len(sents)):
            reit_pairs += 1
            if lemma_sets[idx] & lemma_sets[idx - 1]:
                reit_hits += 1
            has_tie = (
                bool(lemma_sets[idx] & topic_lemmas)
                or bool(lemma_sets[idx] & lemma_sets[idx - 1])
                or sents[idx].opening_transition_role != "bare"
            )
            if has_tie:
                unified += 1

            prev_key = _opener_key(sents[idx - 1])
            curr_key = _opener_key(sents[idx])
            if prev_key and curr_key and prev_key == curr_key:
                duplicate_transitions.append(
                    (sents[idx].start, sents[idx].start + len(curr_key), curr_key)
                )

        unity_scores.append(unified / max(1, len(sents) - 1))

    # Also check back-to-back identical transition markers across adjacent paragraphs.
    substantive_paras = [b for b in para_blocks if b.sentences and len(b.text.split()) >= 6]
    for idx in range(1, len(substantive_paras)):
        prev_para = substantive_paras[idx - 1]
        curr_para = substantive_paras[idx]
        curr_open = _opener_key(curr_para.sentences[0])
        if not curr_open:
            continue
        prev_open = _opener_key(prev_para.sentences[0])
        prev_close = _opener_key(prev_para.sentences[-1])
        if curr_open == prev_open or curr_open == prev_close:
            s0 = curr_para.sentences[0]
            dup_entry = (s0.start, s0.start + len(curr_open), curr_open)
            if dup_entry not in duplicate_transitions:
                duplicate_transitions.append(dup_entry)

    lexical_reiteration = (reit_hits / reit_pairs) if reit_pairs > 0 else 0.0
    mean_unity = (sum(unity_scores) / len(unity_scores)) if unity_scores else 1.0

    # 2. Transition role diversity (DepEd Grade 8 Q1).
    roles = tuple(s.opening_transition_role for s in para_sents)
    non_bare = [r for r in roles if r != "bare"]
    if len(non_bare) >= 2:
        counts = Counter(non_bare)
        total = len(non_bare)
        max_ent = math.log2(total)
        if max_ent > 0:
            ent = -sum((c / total) * math.log2(c / total) for c in counts.values())
            role_diversity = max(0.0, min(1.0, ent / max_ent))
        else:
            role_diversity = 1.0
    elif len(non_bare) == 1:
        role_diversity = 1.0
    else:
        role_diversity = 0.0

    # 3. Mean subject-verb distance & sentence-class balance (DepEd KS2 G4-6).
    sv_dists = [s.subject_verb_distance for s in para_sents if s.verb_chains]
    mean_sv = (sum(sv_dists) / len(sv_dists)) if sv_dists else 0.0

    class_counts: Counter[str] = Counter(s.sentence_class for s in para_sents)
    non_frag = [s.sentence_class for s in para_sents if s.sentence_class != "fragment"]
    if len(non_frag) >= 3:
        nf_counts = Counter(non_frag)
        total_nf = len(non_frag)
        max_cls_ent = math.log2(min(4, total_nf))
        if max_cls_ent > 0 and len(nf_counts) > 1:
            cls_ent = -sum((c / total_nf) * math.log2(c / total_nf) for c in nf_counts.values())
            clause_balance = max(0.0, min(1.0, cls_ent / max_cls_ent))
        else:
            clause_balance = 0.0
    else:
        clause_balance = 1.0

    # 4. Unintroduced non-universal acronyms (DepEd SHS Mechanics).
    introduced: set[str] = set()
    unintroduced: list[tuple[int, int, str]] = []
    flagged_acr: set[str] = set()

    # Check parenthetical expansions across whole masked_text first with positions.
    intro_positions: dict[str, int] = {}
    for m_intro in re.finditer(r"[A-Za-z][A-Za-z\s\-]{3,65}\(\s*([A-Z]{2,6})s?\s*\)", doc.masked_text):
        acr = m_intro.group(1)
        if acr not in intro_positions:
            intro_positions[acr] = m_intro.start()

    for sent in para_sents:
        sent_masked = doc.masked_text[sent.start : sent.end]
        for am in _ACRONYM_RE.finditer(sent_masked):
            acr = am.group(1)
            if acr in _UNIVERSAL_ACRONYMS:
                continue
            abs_s = sent.start + am.start(1)
            abs_e = sent.start + am.end(1)
            if acr in intro_positions and intro_positions[acr] <= abs_s:
                introduced.add(acr)
                continue
            # Also skip if immediately followed by "(Full Expansion)"
            tail_after = doc.masked_text[abs_e : min(len(doc.masked_text), abs_e + 60)]
            if re.match(r"\s*\([A-Z][a-z]+", tail_after):
                introduced.add(acr)
                continue
            if acr not in introduced and acr not in flagged_acr:
                flagged_acr.add(acr)
                unintroduced.append((abs_s, abs_e, acr))

    return DiscourseProfile(
        lexical_reiteration_ratio=lexical_reiteration,
        paragraph_unity_scores=tuple(unity_scores),
        mean_paragraph_unity=mean_unity,
        transition_roles=roles,
        transition_role_diversity=role_diversity,
        duplicate_adjacent_transitions=tuple(duplicate_transitions),
        unintroduced_acronyms=tuple(unintroduced),
        mean_sv_distance=mean_sv,
        clause_structure_balance=clause_balance,
        sentence_classes=dict(class_counts),
    )
