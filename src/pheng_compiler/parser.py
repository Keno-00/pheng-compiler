"""Markdown-aware prose extraction and AST builder preserving exact source offsets."""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from typing import Any

from pheng_compiler.models import Span
from pheng_compiler.syntax import Clause, RuleBasedSyntaxAnalyzer, SyntaxAnalyzer, Token, VerbChain

ABBREVIATIONS: tuple[str, ...] = (
    "Mr.",
    "Mrs.",
    "Ms.",
    "Dr.",
    "Prof.",
    "Rev.",
    "Hon.",
    "Sen.",
    "Rep.",
    "Atty.",
    "Engr.",
    "Gen.",
    "Col.",
    "Pres.",
    "Gov.",
    "Sec.",
    "No.",
    "Vol.",
    "Inc.",
    "Corp.",
    "Ltd.",
    "Co.",
    "Jr.",
    "Sr.",
    "St.",
    "Ave.",
    "Blvd.",
    "Brgy.",
    "e.g.",
    "i.e.",
    "etc.",
    "vs.",
    "al.",
    "Ph.D.",
    "M.A.",
    "B.S.",
    "a.m.",
    "p.m.",
)

_FENCE_RE = re.compile(
    r"(?ms)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$"
)
_INLINE_CODE_RE = re.compile(r"(`+)([^`\n]+?)\1")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+(?:\s+\"[^\"]*\")?)\)")
_BARE_URL_RE = re.compile(r"https?://[^\s<>()]+")
_BLOCKQUOTE_RE = re.compile(r"(?m)^[ \t]*>.*$")
_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s+[^>]*)?>")
_TABLE_SEP_RE = re.compile(
    r"(?m)^[ \t]*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?[ \t]*$"
)
_TABLE_ROW_RE = re.compile(r"^[ \t]*\|.*\|[ \t]*$")
_HR_RE = re.compile(r"(?m)^[ \t]{0,3}(?:[-*_][ \t]*){3,}$")
_HEADING_PREFIX_RE = re.compile(r"^[ \t]{0,3}(#{1,6})\s+(.*)$")
_LIST_PREFIX_RE = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])\s+(.*)$")
_WORD_COUNT_RE = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")


@dataclass(frozen=True, slots=True)
class Sentence:
    """A parsed prose sentence with exact document offsets and syntactic analysis."""

    text: str
    start: int
    end: int
    block_index: int
    sentence_index: int
    word_count: int
    tokens: tuple[Token, ...]
    clauses: tuple[Clause, ...]
    verb_chains: tuple[VerbChain, ...]
    is_question: bool
    is_imperative_opening: bool
    sentence_class: str = "simple"
    subject_verb_distance: int = 0
    opening_transition_role: str = "bare"
    has_comma_splice: bool = False


@dataclass(frozen=True, slots=True)
class ProseBlock:
    """A Markdown prose block (paragraph, heading, or list item)."""

    kind: str  # "paragraph" | "heading" | "list_item"
    text: str
    start: int
    end: int
    block_index: int
    heading_level: int = 0
    sentences: tuple[Sentence, ...] = ()


@dataclass(frozen=True, slots=True)
class ProseDocument:
    """Top-level parsed document with raw text, masked prose text, and AST nodes."""

    raw_text: str
    masked_text: str
    blocks: tuple[ProseBlock, ...]
    sentences: tuple[Sentence, ...]
    line_starts: tuple[int, ...]
    stylometry: Any = None
    voice_drift: Any = None
    discourse: Any = None

    def span_from_offsets(self, start: int, end: int) -> Span:
        """Convert 0-based character offsets into 1-based line/column Span."""
        clamped_start = max(0, min(start, len(self.raw_text)))
        clamped_end = max(clamped_start, min(end, len(self.raw_text)))
        line, col = self._offset_to_line_col(clamped_start)
        end_line, end_col = self._offset_to_line_col(clamped_end)
        excerpt = self.raw_text[clamped_start:clamped_end]
        return Span(
            start=clamped_start,
            end=clamped_end,
            line=line,
            col=col,
            end_line=end_line,
            end_col=end_col,
            excerpt=excerpt,
        )

    def _offset_to_line_col(self, offset: int) -> tuple[int, int]:
        line_idx = bisect.bisect_right(self.line_starts, offset) - 1
        line_start = self.line_starts[line_idx]
        return line_idx + 1, (offset - line_start) + 1


def _compute_line_starts(text: str) -> tuple[int, ...]:
    starts = [0]
    for idx, ch in enumerate(text):
        if ch == "\n":
            starts.append(idx + 1)
    return tuple(starts)


def _blank_preserving_newlines(buf: list[str], start: int, end: int) -> None:
    for idx in range(start, end):
        if buf[idx] != "\n":
            buf[idx] = " "


def mask_non_prose(text: str) -> str:
    """Mask Markdown code blocks, inline code, URLs, blockquotes, and HTML tags.

    Replaces masked characters with spaces while keeping `\n` intact so every
    character offset maps 1:1 to the original document.
    """
    buf = list(text)

    for pattern in (_FENCE_RE, _BLOCKQUOTE_RE, _TABLE_SEP_RE, _HR_RE, _INLINE_CODE_RE, _HTML_TAG_RE):
        for match in pattern.finditer("".join(buf)):
            _blank_preserving_newlines(buf, match.start(), match.end())

    current = "".join(buf)
    for match in _MD_LINK_RE.finditer(current):
        # Preserve the anchor label in-place; mask only `[`, `]`, and `(url)`.
        _blank_preserving_newlines(buf, match.start(), match.start(1))
        _blank_preserving_newlines(buf, match.end(1), match.end())

    current = "".join(buf)
    for match in _BARE_URL_RE.finditer(current):
        _blank_preserving_newlines(buf, match.start(), match.end())

    return "".join(buf)


def _ends_with_abbreviation(prefix: str) -> bool:
    for abbr in ABBREVIATIONS:
        if prefix.endswith(abbr):
            before = len(prefix) - len(abbr)
            if before == 0 or not prefix[before - 1].isalpha():
                return True
    # Initials like "J." or "R."
    if len(prefix) >= 2 and prefix[-1] == "." and prefix[-2].isupper():
        if len(prefix) == 2 or not prefix[-3].isalpha():
            return True
    return False


def _split_sentences(block_text: str, block_start: int) -> list[tuple[str, int, int]]:
    """Split a prose block into (sentence_text, abs_start, abs_end)."""
    results: list[tuple[str, int, int]] = []
    n = len(block_text)
    seg_start = 0
    i = 0

    while i < n:
        ch = block_text[i]
        if ch in ".!?":
            # Consume consecutive punctuation like "?!" or "..."
            end_punct = i + 1
            while end_punct < n and block_text[end_punct] in ".!?":
                end_punct += 1
            # Consume optional closing quotes or parentheses.
            while end_punct < n and block_text[end_punct] in "\"'”’)":
                end_punct += 1

            prefix = block_text[seg_start : i + 1]
            is_decimal = (
                ch == "."
                and i > 0
                and i + 1 < n
                and block_text[i - 1].isdigit()
                and block_text[i + 1].isdigit()
            )
            followed_by_boundary = end_punct == n or block_text[end_punct].isspace()

            if not is_decimal and followed_by_boundary and not _ends_with_abbreviation(prefix):
                raw_seg = block_text[seg_start:end_punct]
                stripped = raw_seg.strip()
                if stripped:
                    lead_ws = len(raw_seg) - len(raw_seg.lstrip())
                    abs_start = block_start + seg_start + lead_ws
                    abs_end = abs_start + len(stripped)
                    results.append((stripped, abs_start, abs_end))
                seg_start = end_punct
                i = end_punct
                continue
        i += 1

    tail = block_text[seg_start:]
    stripped_tail = tail.strip()
    if stripped_tail:
        lead_ws = len(tail) - len(tail.lstrip())
        abs_start = block_start + seg_start + lead_ws
        abs_end = abs_start + len(stripped_tail)
        results.append((stripped_tail, abs_start, abs_end))

    return results


def _extract_raw_blocks(masked_text: str) -> list[tuple[str, str, int, int, int]]:
    """Return list of (kind, text, start, end, heading_level) from masked_text."""
    blocks: list[tuple[str, str, int, int, int]] = []
    lines = masked_text.splitlines(keepends=True)

    offset = 0
    para_lines: list[str] = []
    para_start: int | None = None
    para_end: int = 0

    def flush_paragraph() -> None:
        nonlocal para_lines, para_start, para_end
        if para_lines and para_start is not None:
            joined = "".join(para_lines)
            stripped = joined.strip()
            if stripped:
                lead = len(joined) - len(joined.lstrip())
                abs_start = para_start + lead
                abs_end = abs_start + len(stripped)
                blocks.append(("paragraph", stripped, abs_start, abs_end, 0))
        para_lines = []
        para_start = None
        para_end = 0

    for line in lines:
        line_len = len(line)
        content = line.rstrip("\r\n")
        if not content.strip():
            flush_paragraph()
            offset += line_len
            continue

        h_match = _HEADING_PREFIX_RE.match(content)
        if h_match:
            flush_paragraph()
            level = len(h_match.group(1))
            body = h_match.group(2).strip()
            if body:
                abs_start = offset + h_match.start(2)
                abs_end = abs_start + len(body)
                blocks.append(("heading", body, abs_start, abs_end, level))
            offset += line_len
            continue

        l_match = _LIST_PREFIX_RE.match(content)
        if l_match:
            flush_paragraph()
            body = l_match.group(1).strip()
            if body:
                abs_start = offset + l_match.start(1)
                abs_end = abs_start + len(body)
                blocks.append(("list_item", body, abs_start, abs_end, 0))
            offset += line_len
            continue

        if _TABLE_ROW_RE.match(content):
            flush_paragraph()
            stripped = content.strip()
            if stripped:
                lead = len(content) - len(content.lstrip())
                abs_start = offset + lead
                abs_end = abs_start + len(stripped)
                blocks.append(("table_row", stripped, abs_start, abs_end, 0))
            offset += line_len
            continue

        if para_start is None:
            para_start = offset
        para_lines.append(line)
        para_end = offset + line_len
        offset += line_len

    flush_paragraph()
    return blocks


def parse_document(text: str, analyzer: SyntaxAnalyzer | None = None) -> ProseDocument:
    """Parse raw Markdown/prose text into a ProseDocument with exact spans."""
    syntax = analyzer or RuleBasedSyntaxAnalyzer()
    masked = mask_non_prose(text)
    line_starts = _compute_line_starts(text)
    raw_blocks = _extract_raw_blocks(masked)

    prose_blocks: list[ProseBlock] = []
    all_sentences: list[Sentence] = []

    for b_idx, (kind, b_text, b_start, b_end, h_level) in enumerate(raw_blocks):
        sent_slices = _split_sentences(b_text, b_start)
        block_sents: list[Sentence] = []
        for s_text, s_start, s_end in sent_slices:
            analysis = syntax.analyze_sentence(s_text, s_start)
            word_count = len(_WORD_COUNT_RE.findall(s_text))
            sent_obj = Sentence(
                text=s_text,
                start=s_start,
                end=s_end,
                block_index=b_idx,
                sentence_index=len(all_sentences),
                word_count=word_count,
                tokens=analysis.tokens,
                clauses=analysis.clauses,
                verb_chains=analysis.verb_chains,
                is_question=s_text.rstrip().endswith("?"),
                is_imperative_opening=analysis.is_imperative_opening,
                sentence_class=analysis.sentence_class,
                subject_verb_distance=analysis.subject_verb_distance,
                opening_transition_role=analysis.opening_transition_role,
                has_comma_splice=analysis.has_comma_splice,
            )
            block_sents.append(sent_obj)
            all_sentences.append(sent_obj)

        prose_blocks.append(
            ProseBlock(
                kind=kind,
                text=b_text,
                start=b_start,
                end=b_end,
                block_index=b_idx,
                heading_level=h_level,
                sentences=tuple(block_sents),
            )
        )

    return ProseDocument(
        raw_text=text,
        masked_text=masked,
        blocks=tuple(prose_blocks),
        sentences=tuple(all_sentences),
        line_starts=line_starts,
    )
