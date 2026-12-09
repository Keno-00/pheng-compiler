"""Stateful multi-turn CompileSession with diff-aware anti-shallow-patch gate and momentum tracking."""

from __future__ import annotations

import re
from collections import deque
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any, Iterable

from pheng_compiler.compiler import PhengCompiler
from pheng_compiler.models import (
    CompileResult,
    Diagnostic,
    ProfileName,
    RuleFamily,
    Severity,
)
from pheng_compiler.parser import ProseDocument, parse_document

_WORD_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")

# Only rhetorical/hype/caricature rules trigger the shallow-patch guard.
# Genuine local_edit fixes (spelling AI003, mass nouns LEX005, units LEX002, etc.) are never blocked.
_SHALLOW_PATCH_GUARD_CODES: frozenset[str] = frozenset(
    {"AI001", "AI002", "DISC006", "DISC008", "DISC009", "PUR003", "ACAD001"}
)

_STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "been", "being", "by", "can",
        "could", "did", "do", "does", "for", "from", "had", "has", "have", "he",
        "her", "his", "i", "if", "in", "into", "is", "it", "its", "may", "might",
        "must", "my", "no", "not", "of", "on", "or", "our", "shall", "she", "should",
        "so", "that", "the", "their", "them", "there", "these", "they", "this",
        "those", "to", "was", "we", "were", "what", "when", "where", "which", "who",
        "will", "with", "would", "you", "your",
    }
)


@dataclass(frozen=True, slots=True)
class TrackedRewriteSentence:
    """A previously flagged rhetorical sentence awaiting genuine structural rewrite."""

    text: str
    words: tuple[str, ...]
    content_words: frozenset[str]
    codes: tuple[str, ...]


def _extract_words(text: str) -> tuple[str, ...]:
    return tuple(w.lower() for w in _WORD_RE.findall(text))


def _content_set(words: tuple[str, ...]) -> frozenset[str]:
    return frozenset(w for w in words if len(w) > 2 and w not in _STOPWORDS)


def extract_rewrite_targets(
    doc: ProseDocument,
    diagnostics: Iterable[Diagnostic],
) -> list[TrackedRewriteSentence]:
    """Identify sentences from a failed compile that require structural rewrite, not synonym patching."""
    diag_list = [d for d in diagnostics if d.code in _SHALLOW_PATCH_GUARD_CODES]
    if not diag_list:
        return []

    targets: list[TrackedRewriteSentence] = []
    seen_texts: set[str] = set()
    for sent in doc.sentences:
        overlapping = sorted(
            {
                d.code
                for d in diag_list
                if not (d.span.end <= sent.start or d.span.start >= sent.end)
            }
        )
        if not overlapping:
            continue
        words = _extract_words(sent.text)
        if len(words) < 6:
            continue
        norm = " ".join(words)
        if norm in seen_texts:
            continue
        seen_texts.add(norm)
        targets.append(
            TrackedRewriteSentence(
                text=sent.text,
                words=words,
                content_words=_content_set(words),
                codes=tuple(overlapping),
            )
        )
    return targets


def detect_shallow_patches(
    previous_targets: Iterable[TrackedRewriteSentence],
    curr_doc: ProseDocument,
    curr_diagnostics: Iterable[Diagnostic],
    *,
    severity: Severity = Severity.ERROR,
    seq_threshold: float = 0.72,
    jaccard_threshold: float = 0.62,
) -> tuple[list[Diagnostic], list[TrackedRewriteSentence]]:
    """Detect lazy synonym-swapping edits against previously flagged rhetorical sentences.

    Returns (new_ai006_diagnostics, still_pending_targets).
    """
    target_list = list(previous_targets)
    if not target_list:
        return [], []

    curr_diags = list(curr_diagnostics)
    patch_diags: list[Diagnostic] = []
    remaining: list[TrackedRewriteSentence] = []
    flagged_spans: set[tuple[int, int]] = set()

    for target in target_list:
        best_sent = None
        best_seq = 0.0
        best_jacc = 0.0

        for sent in curr_doc.sentences:
            new_words = _extract_words(sent.text)
            if len(new_words) < 5:
                continue
            if new_words == target.words:
                # Identical sentence; original rules already handle it.
                best_sent = None
                break
            seq_ratio = SequenceMatcher(None, target.words, new_words).ratio()
            if seq_ratio < seq_threshold:
                continue
            new_content = _content_set(new_words)
            union = target.content_words | new_content
            jacc = (len(target.content_words & new_content) / len(union)) if union else 0.0
            if jacc >= jaccard_threshold and seq_ratio > best_seq:
                best_seq = seq_ratio
                best_jacc = jacc
                best_sent = sent

        if best_sent is None:
            continue

        # Skip if the new sentence STILL triggers one of the original flagged codes (already caught).
        already_caught = any(
            d.code in target.codes
            and not (d.span.end <= best_sent.start or d.span.start >= best_sent.end)
            for d in curr_diags
        )
        if already_caught:
            remaining.append(target)
            continue

        span_key = (best_sent.start, best_sent.end)
        if span_key in flagged_spans:
            remaining.append(target)
            continue
        flagged_spans.add(span_key)
        remaining.append(target)

        codes_label = "/".join(target.codes)
        pct = int(round(best_seq * 100))
        patch_diags.append(
            Diagnostic(
                code="AI006",
                family=RuleFamily.AI,
                severity=severity,
                rule_title="Shallow Synonym-Patch on Rewrite-Required Sentence",
                message=(
                    f"Shallow synonym-patch detected ({pct}% sentence skeleton overlap with "
                    f"previously flagged {codes_label} sentence)."
                ),
                span=curr_doc.span_from_offsets(best_sent.start, best_sent.end),
                directive=(
                    "Kindly discard the previously flagged sentence skeleton and rewrite the idea "
                    "directly around the concrete fact rather than swapping a few words."
                ),
                matched_text=best_sent.text,
                suggestions=(
                    "Rewrite the sentence from scratch in Standard PhEng instead of substituting synonyms inside the same rhetorical frame.",
                ),
            )
        )

    return patch_diags, remaining


class CompileSession:
    """Stateful compiler wrapper enforcing diff-aware anti-cheating and multi-turn momentum."""

    def __init__(
        self,
        compiler: PhengCompiler | None = None,
        *,
        max_history: int = 20,
    ) -> None:
        self.compiler = compiler or PhengCompiler()
        self._pending_targets: list[TrackedRewriteSentence] = []
        self._history: deque[dict[str, Any]] = deque(maxlen=max_history)

    def reset(self) -> None:
        """Clear tracked rewrite sentences and turn history for a fresh document."""
        self._pending_targets = []
        self._history.clear()

    def seed_from_previous_draft(
        self,
        prev_text: str,
        *,
        profile: str | ProfileName = ProfileName.GENERAL,
        strict: bool = False,
        disabled_rules: Iterable[str] = (),
    ) -> CompileResult:
        """Analyze an earlier draft file to seed anti-shallow-patch targets (used by CLI --prev-draft)."""
        prev_res = self.compiler.compile(
            prev_text,
            profile=profile,
            strict=strict,
            disabled_rules=disabled_rules,
        )
        prev_doc = parse_document(prev_text, analyzer=self.compiler.analyzer)
        self._pending_targets = extract_rewrite_targets(prev_doc, prev_res.diagnostics)
        return prev_res

    def compile(
        self,
        text: str,
        *,
        profile: str | ProfileName = ProfileName.GENERAL,
        strict: bool = False,
        disabled_rules: Iterable[str] = (),
    ) -> CompileResult:
        """Compile text while checking for shallow synonym-patches and tracking session momentum."""
        disabled = {code.strip().upper() for code in disabled_rules if code.strip()}
        base_result = self.compiler.compile(
            text,
            profile=profile,
            strict=strict,
            disabled_rules=disabled,
        )
        curr_doc = parse_document(text, analyzer=self.compiler.analyzer)

        patch_diags: list[Diagnostic] = []
        remaining_targets: list[TrackedRewriteSentence] = []
        if "AI006" not in disabled and self._pending_targets:
            patch_diags, remaining_targets = detect_shallow_patches(
                self._pending_targets,
                curr_doc,
                base_result.diagnostics,
            )

        if patch_diags:
            merged_diags = tuple(
                sorted(
                    [*base_result.diagnostics, *patch_diags],
                    key=lambda d: (d.span.start, d.span.end, d.code, d.message),
                )
            )
            score = self.compiler._compute_score(merged_diags)
            passed = score.error_count == 0
            exit_code = 0 if passed else 1
        else:
            merged_diags = base_result.diagnostics
            score = base_result.score
            passed = base_result.passed
            exit_code = base_result.exit_code

        # Update pending rewrite targets for the next revision turn.
        new_targets = extract_rewrite_targets(curr_doc, merged_diags)
        if passed:
            self._pending_targets = []
        else:
            seen_norms = {" ".join(t.words) for t in new_targets}
            merged_targets = list(new_targets)
            for rem in remaining_targets:
                norm = " ".join(rem.words)
                if norm not in seen_norms:
                    seen_norms.add(norm)
                    merged_targets.append(rem)
            self._pending_targets = merged_targets

        self._history.append(
            {
                "passed": passed,
                "score": score.overall,
                "error_count": score.error_count,
                "warning_count": score.warning_count,
                "by_deped_pillar": dict(score.by_deped_pillar),
            }
        )

        stats = dict(base_result.stats)
        stats["session_momentum"] = self.session_momentum()

        return CompileResult(
            passed=passed,
            exit_code=exit_code,
            profile=base_result.profile,
            strict=strict,
            score=score,
            diagnostics=merged_diags,
            stats=stats,
        )

    def session_momentum(self) -> dict[str, Any]:
        """Summarize rolling multi-turn pass streak and momentum decay."""
        turns = list(self._history)
        turn_count = len(turns)
        pass_streak = 0
        for item in reversed(turns):
            if item["passed"]:
                pass_streak += 1
            else:
                break
        recent = turns[-5:]
        recent_pass_rate = (
            round(sum(1 for item in recent if item["passed"]) / len(recent), 3)
            if recent
            else 1.0
        )
        # Momentum decay: agent passed at least one earlier turn, then failed the last 2 turns.
        had_earlier_pass = any(item["passed"] for item in turns[:-2]) if turn_count >= 3 else False
        recent_two_failed = turn_count >= 2 and not turns[-1]["passed"] and not turns[-2]["passed"]

        # Per-DepEd-pillar mastery averages and drift telemetry.
        pillar_averages: dict[str, float] = {}
        pillar_drift: list[str] = []
        pillar_keys = ("organization", "coherence_cohesion", "language_use", "mechanics")
        for pkey in pillar_keys:
            vals = [item["by_deped_pillar"][pkey] for item in turns if pkey in item.get("by_deped_pillar", {})]
            if vals:
                pillar_averages[pkey] = round(sum(vals) / len(vals), 1)
                if len(vals) >= 3:
                    prior_avg = sum(vals[:-1]) / len(vals[:-1])
                    if vals[-1] <= prior_avg - 10.0:
                        pillar_drift.append(pkey)

        return {
            "turn_count": turn_count,
            "pass_streak": pass_streak,
            "recent_pass_rate": recent_pass_rate,
            "pending_rewrite_targets": len(self._pending_targets),
            "momentum_decay": had_earlier_pass and recent_two_failed,
            "pillar_averages": pillar_averages,
            "pillar_drift": pillar_drift,
        }
