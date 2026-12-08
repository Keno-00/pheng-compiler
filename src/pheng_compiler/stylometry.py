"""Deterministic quantitative stylometry and rhetorical-scaffolding analysis."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pheng_compiler.parser import ProseDocument

_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*")

_TRICOLON_ITEM = r"[A-Za-z0-9][A-Za-z0-9\-–'’]*(?:\s+[A-Za-z0-9][A-Za-z0-9\-–'’]*){0,5}"
_TRICOLON_RE = re.compile(
    rf"\b({_TRICOLON_ITEM}),\s+({_TRICOLON_ITEM}),\s+and\s+({_TRICOLON_ITEM})\b"
)
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_DISCOURSE_STARTERS: frozenset[str] = frozenset(
    {
        "however",
        "therefore",
        "moreover",
        "furthermore",
        "consequently",
        "meanwhile",
        "afterward",
        "afterwards",
        "specifically",
        "additionally",
        "first",
        "second",
        "third",
        "finally",
        "then",
    }
)

_ANTITHESIS_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b(?:is|was|are|were)\s+not\s+[^.!?\n,;]{2,60}?,\s+but\s+",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:did|does|do)\s+not\s+[^.!?\n]{2,70}?\.\s+(?:It|This|That|They)\s+[A-Za-z]+\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bmore\s+[A-Za-z]+(?:\s+[A-Za-z]+){0,3}\s+in\s+[^.!?\n]{2,45}?\s+than\s+in\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b[A-Za-z]{3,}\s+rather\s+than\s+[A-Za-z]{3,}\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bwhere\s+[^.!?\n]{3,55}?\s+and\s+where\s+[^.!?\n]{3,55}\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bnot\s+(?:just|only|merely|simply)\s+[^.!?\n]{2,55}?"
        r"(?:,\s*but\s+(?:also\s+)?|[—\-;]+\s*(?:it|this|they)\s+)",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:(?:it|that|this|there)['’]s|is|was|are|were|isn['’]t|aren['’]t)\s+"
        r"(?:not\s+)?[^.!?\n]{2,65}?(?:\s*(?:—|--|;|\.\s+)\s*|,\s+)"
        r"(?:it|this|that|they)\s*(?:is|['’]s|are|['’]re|was|were)\b",
        re.IGNORECASE,
    ),
)

_DRAMATIC_COLON_RE = re.compile(r":\s+([A-Za-z][^.!?\n]{10,})")
_LABEL_WORDS_SKIP: frozenset[str] = frozenset(
    {
        "note",
        "example",
        "examples",
        "warning",
        "tip",
        "important",
        "caution",
        "summary",
        "syntax",
        "usage",
        "output",
        "input",
        "default",
        "status",
        "result",
        "results",
        "option",
        "options",
        "profiles",
        "follows",
        "following",
        "steps",
        "below",
    }
)
_SECTION_REF_BEFORE_COLON_RE = re.compile(r"\b(?:Figure|Table|Step|Section)\s+\d+$", re.IGNORECASE)
_SHORT_LABEL_PREFIX_RE = re.compile(r"^[A-Za-z0-9 \-'’()]{1,22}$")
_OPENER_FUNCTION_PREFIXES: frozenset[str] = frozenset(
    {"the", "a", "an", "in", "on", "at", "for", "to", "by", "this", "that"}
)

# Empirically overrepresented RLHF stance/hype lexical markers (Paech et al., ICLR 2026;
# Shaib et al., COLM 2026). Evaluated strictly as document-level density, never single-word bans.
_RLHF_BUZZWORD_RE = re.compile(
    r"\b(?:bolster(?:s|ed|ing)?|catalyz(?:e|es|ed|ing)|comprehensive|crucial|"
    r"delv(?:e|es|ed|ing)|elevat(?:e|es|ed|ing)|embark(?:s|ed|ing)?|empower(?:s|ed|ing)?|"
    r"foster(?:s|ed|ing)?|harness(?:es|ed|ing)?|holistic|interplay|intricate|landscape|"
    r"leverag(?:e|es|ed|ing)|meticulous(?:ly)?|multifaceted|myriad|navigat(?:e|es|ed|ing)|"
    r"nuanced|paradigm|pivotal|realm|resonat(?:e|es|ed|ing)|robust|seamless(?:ly)?|"
    r"spearhead(?:s|ed|ing)?|streamlin(?:e|es|ed|ing)|synergy|tapestry|testament|"
    r"transformative|underscor(?:e|es|ed|ing)|vibrant)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class StylometricMatch:
    """A single localized rhetorical-scaffolding match in the document."""

    kind: str
    start: int
    end: int
    text: str


@dataclass(frozen=True, slots=True)
class StylometricProfile:
    """Deterministic quantitative stylometry summary across body paragraphs."""

    tricolon_matches: tuple[StylometricMatch, ...]
    tricolon_per_100_words: float
    antithesis_matches: tuple[StylometricMatch, ...]
    dramatic_colon_matches: tuple[StylometricMatch, ...]
    sentence_length_cv: float
    opener_entropy: float
    body_word_count: int
    body_paragraph_count: int
    body_sentence_count: int = 0
    ai_buzzword_matches: tuple[StylometricMatch, ...] = ()
    ai_buzzword_per_100_words: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize quantitative counts and metrics for CompileResult.stats."""
        return {
            "tricolon_count": len(self.tricolon_matches),
            "tricolon_per_100_words": round(self.tricolon_per_100_words, 3),
            "antithesis_count": len(self.antithesis_matches),
            "dramatic_colon_count": len(self.dramatic_colon_matches),
            "sentence_length_cv": round(self.sentence_length_cv, 3),
            "opener_entropy": round(self.opener_entropy, 3),
            "ai_buzzword_count": len(self.ai_buzzword_matches),
            "ai_buzzword_per_100_words": round(self.ai_buzzword_per_100_words, 3),
            "body_word_count": self.body_word_count,
            "body_paragraph_count": self.body_paragraph_count,
            "body_sentence_count": self.body_sentence_count,
        }


def _inside_parens(text: str, pos: int) -> bool:
    prefix = text[:pos]
    return prefix.count("(") > prefix.count(")")


_DISCOURSE_COMMA_TAIL_WORDS: frozenset[str] = _DISCOURSE_STARTERS | {
    "instance",
    "example",
    "addition",
    "contrast",
    "general",
    "fact",
    "particular",
    "core",
    "overall",
    "still",
    "instead",
    "accordingly",
    "similarly",
    "summary",
}


def _preceded_by_list_comma(sent_masked: str, start: int) -> bool:
    before = sent_masked[:start].rstrip()
    if not before.endswith(","):
        return False
    # Allow sentence-initial discourse commas like "Finally, A, B, and C"
    # or "For instance, A, B, and C".
    before_comma = before[:-1].strip()
    words = _WORD_RE.findall(before_comma)
    if words and len(words) <= 3 and words[-1].lower() in _DISCOURSE_COMMA_TAIL_WORDS:
        return False
    return True


def _extract_tricolons(doc: ProseDocument) -> tuple[StylometricMatch, ...]:
    matches: list[StylometricMatch] = []
    for sent in doc.sentences:
        if doc.blocks[sent.block_index].kind != "paragraph":
            continue
        sent_masked = doc.masked_text[sent.start : sent.end]
        for m in _TRICOLON_RE.finditer(sent_masked):
            if _inside_parens(sent_masked, m.start()):
                continue
            # Exclude trailing 3 items of a 4+ item list ("A, B, C, and D").
            if _preceded_by_list_comma(sent_masked, m.start()):
                continue
            full_text = m.group(0)
            if _YEAR_RE.search(full_text) or "&" in full_text:
                continue
            parts = [m.group(1).strip(), m.group(2).strip(), m.group(3).strip()]
            valid = True
            for part in parts:
                words = _WORD_RE.findall(part)
                if not words or len(words) > 7:
                    valid = False
                    break
                if words[0].lower() in _DISCOURSE_STARTERS:
                    valid = False
                    break
            if not valid:
                continue
            abs_start = sent.start + m.start()
            abs_end = sent.start + m.end()
            matches.append(
                StylometricMatch(
                    kind="tricolon",
                    start=abs_start,
                    end=abs_end,
                    text=doc.raw_text[abs_start:abs_end],
                )
            )
    return tuple(matches)


def _extract_antitheses(doc: ProseDocument) -> tuple[StylometricMatch, ...]:
    matches: list[StylometricMatch] = []
    occupied: list[tuple[int, int]] = []
    for block in doc.blocks:
        if block.kind != "paragraph":
            continue
        block_masked = doc.masked_text[block.start : block.end]
        for pattern in _ANTITHESIS_PATTERNS:
            for m in pattern.finditer(block_masked):
                abs_start = block.start + m.start()
                abs_end = block.start + m.end()
                if any(not (abs_end <= s or abs_start >= e) for s, e in occupied):
                    continue
                occupied.append((abs_start, abs_end))
                matches.append(
                    StylometricMatch(
                        kind="antithesis",
                        start=abs_start,
                        end=abs_end,
                        text=doc.raw_text[abs_start:abs_end],
                    )
                )
    matches.sort(key=lambda item: (item.start, item.end))
    return tuple(matches)


def _extract_dramatic_colons(doc: ProseDocument) -> tuple[StylometricMatch, ...]:
    from pheng_compiler.syntax import RuleBasedSyntaxAnalyzer

    analyzer = RuleBasedSyntaxAnalyzer()
    matches: list[StylometricMatch] = []
    for block in doc.blocks:
        if block.kind != "paragraph":
            continue
        block_masked = doc.masked_text[block.start : block.end]
        for m in _DRAMATIC_COLON_RE.finditer(block_masked):
            colon_rel = m.start()
            if _inside_parens(block_masked, colon_rel):
                continue
            if colon_rel > 0 and block_masked[colon_rel - 1].isdigit():
                continue

            # Check prefix within the current line of the paragraph.
            line_start = block_masked.rfind("\n", 0, colon_rel) + 1
            before_colon = block_masked[line_start:colon_rel].strip().strip("*")
            if not before_colon:
                continue
            if _SHORT_LABEL_PREFIX_RE.match(before_colon):
                continue
            if _SECTION_REF_BEFORE_COLON_RE.search(before_colon):
                continue
            before_words = _WORD_RE.findall(before_colon)
            if not before_words or before_words[-1].lower() in _LABEL_WORDS_SKIP:
                continue

            tail = m.group(1)
            tail_words = _WORD_RE.findall(tail)
            if len(tail_words) < 4:
                continue

            # Distinguish staged clause/question reveals from plain nominal glossary lists.
            abs_colon = block.start + colon_rel
            sent_end = min(
                (block.start + pos for pos in (block_masked.find(".", colon_rel), block_masked.find("?", colon_rel), block_masked.find("!", colon_rel)) if pos != -1),
                default=block.end,
            )
            full_tail = doc.masked_text[abs_colon + 1 : min(sent_end + 1, block.end)].strip()
            has_question = full_tail.endswith("?")
            if not has_question:
                analysis = analyzer.analyze_sentence(full_tail, 0)
                alpha_toks = [t for t in analysis.tokens if t.text and t.text[0].isalpha()]
                has_finite_reveal = any(t.pos_hint in {"MODAL", "AUX", "VBP"} for t in alpha_toks)
                starts_gerund = bool(alpha_toks) and alpha_toks[0].pos_hint == "VBG"
                if not (has_finite_reveal or starts_gerund):
                    continue

            abs_start = block.start + m.start()
            abs_end = block.start + m.end()
            matches.append(
                StylometricMatch(
                    kind="dramatic_colon",
                    start=abs_start,
                    end=abs_end,
                    text=doc.raw_text[abs_start:abs_end],
                )
            )
    return tuple(matches)


def _extract_ai_buzzwords(doc: ProseDocument) -> tuple[StylometricMatch, ...]:
    matches: list[StylometricMatch] = []
    for block in doc.blocks:
        if block.kind != "paragraph":
            continue
        block_masked = doc.masked_text[block.start : block.end]
        for m in _RLHF_BUZZWORD_RE.finditer(block_masked):
            abs_start = block.start + m.start()
            abs_end = block.start + m.end()
            matches.append(
                StylometricMatch(
                    kind="ai_buzzword",
                    start=abs_start,
                    end=abs_end,
                    text=doc.raw_text[abs_start:abs_end],
                )
            )
    return tuple(matches)


def analyze_stylometry(doc: ProseDocument) -> StylometricProfile:
    """Compute deterministic stylometric and rhetorical-scaffolding metrics."""
    para_blocks = [b for b in doc.blocks if b.kind == "paragraph"]
    para_sentences = [s for s in doc.sentences if doc.blocks[s.block_index].kind == "paragraph"]

    body_word_count = sum(s.word_count for s in para_sentences)
    tricolons = _extract_tricolons(doc)
    antitheses = _extract_antitheses(doc)
    dramatic_colons = _extract_dramatic_colons(doc)
    buzzwords = _extract_ai_buzzwords(doc)

    tricolon_per_100 = (len(tricolons) * 100.0 / body_word_count) if body_word_count > 0 else 0.0
    buzzword_per_100 = (len(buzzwords) * 100.0 / body_word_count) if body_word_count > 0 else 0.0

    # Sentence-length coefficient of variation (CV) across body paragraphs.
    lengths = [s.word_count for s in para_sentences if s.word_count > 0]
    if len(lengths) >= 3:
        mean_len = sum(lengths) / len(lengths)
        if mean_len > 0:
            variance = sum((x - mean_len) ** 2 for x in lengths) / len(lengths)
            sentence_length_cv = math.sqrt(variance) / mean_len
        else:
            sentence_length_cv = 0.0
    else:
        sentence_length_cv = 0.0

    # Normalized Shannon entropy of body-sentence opening 1-2 word keys.
    if len(para_sentences) >= 4:
        openers: list[str] = []
        for s in para_sentences:
            alpha_words = [t.lower for t in s.tokens if t.text and t.text[0].isalpha()]
            if not alpha_words:
                continue
            w0 = alpha_words[0]
            if w0 in _OPENER_FUNCTION_PREFIXES and len(alpha_words) > 1:
                openers.append(f"{w0} {alpha_words[1]}")
            else:
                openers.append(w0)
        if len(openers) >= 4:
            counts = Counter(openers)
            total = len(openers)
            max_entropy = math.log2(total)
            if max_entropy > 0:
                entropy = -sum((c / total) * math.log2(c / total) for c in counts.values())
                opener_entropy = max(0.0, min(1.0, entropy / max_entropy))
            else:
                opener_entropy = 1.0
        else:
            opener_entropy = 1.0
    else:
        opener_entropy = 1.0

    return StylometricProfile(
        tricolon_matches=tricolons,
        tricolon_per_100_words=tricolon_per_100,
        antithesis_matches=antitheses,
        dramatic_colon_matches=dramatic_colons,
        sentence_length_cv=sentence_length_cv,
        opener_entropy=opener_entropy,
        body_word_count=body_word_count,
        body_paragraph_count=len(para_blocks),
        body_sentence_count=len(para_sentences),
        ai_buzzword_matches=buzzwords,
        ai_buzzword_per_100_words=buzzword_per_100,
    )
