"""Core data models for pheng-compiler diagnostics, scoring, and metadata."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """Diagnostic severity levels."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class RuleFamily(str, Enum):
    """Linguistic rule family codes."""

    AI = "AI"
    PUR = "PUR"
    DISC = "DISC"
    PRAG = "PRAG"
    LEX = "LEX"
    TENSE = "TENSE"
    ACAD = "ACAD"


class ProfileName(str, Enum):
    """Supported context profiles for Philippine English prose."""

    GENERAL = "general"
    FORMAL = "formal"
    TECHNICAL = "technical"
    TERSE = "terse"
    ACADEMIC = "academic"
    ACADEMIC_INTL = "academic-intl"


class EvidenceTier(str, Enum):
    """Research backing tier required by RuleMetadata."""

    PHENG_LINGUISTICS = "pheng_linguistics"
    CORPUS_NORM = "corpus_norm"
    INSTITUTIONAL_STANDARD = "institutional_standard"
    EMPIRICAL_AI_SLOP_2025_2026 = "empirical_ai_slop_2025_2026"


@dataclass(frozen=True, slots=True)
class Span:
    """Exact 0-based character and 1-based line/column span in source text."""

    start: int
    end: int
    line: int
    col: int
    end_line: int
    end_col: int
    excerpt: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RuleMetadata:
    """Rich linguistic metadata and agent guidance for a single rule."""

    code: str
    family: RuleFamily
    title: str
    default_severity: Severity
    summary: str
    rationale: str
    linguistic_basis: str
    agent_directive: str
    citations: tuple[str, ...] = ()
    evidence_tier: EvidenceTier = EvidenceTier.PHENG_LINGUISTICS
    examples_bad: tuple[str, ...] = ()
    examples_good: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "family": self.family.value,
            "title": self.title,
            "default_severity": self.default_severity.value,
            "summary": self.summary,
            "rationale": self.rationale,
            "linguistic_basis": self.linguistic_basis,
            "agent_directive": self.agent_directive,
            "evidence_tier": self.evidence_tier.value,
            "citations": list(self.citations),
            "examples_bad": list(self.examples_bad),
            "examples_good": list(self.examples_good),
        }


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A deterministic diagnostic emitted for an AI prose draft."""

    code: str
    family: RuleFamily
    severity: Severity
    message: str
    span: Span
    directive: str
    matched_text: str
    suggestions: tuple[str, ...] = ()
    rule_title: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "family": self.family.value,
            "severity": self.severity.value,
            "rule_title": self.rule_title,
            "message": self.message,
            "matched_text": self.matched_text,
            "span": self.span.to_dict(),
            "directive": self.directive,
            "suggestions": list(self.suggestions),
        }


@dataclass(frozen=True, slots=True)
class ScoreBreakdown:
    """Deterministic alignment score (0-100) across all rule families."""

    overall: int
    by_family: dict[str, int]
    error_count: int
    warning_count: int
    info_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "overall": self.overall,
            "by_family": dict(self.by_family),
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "info_count": self.info_count,
        }


@dataclass(frozen=True, slots=True)
class CompileResult:
    """Complete deterministic output returned by PhengCompiler."""

    passed: bool
    exit_code: int
    profile: ProfileName
    strict: bool
    score: ScoreBreakdown
    diagnostics: tuple[Diagnostic, ...] = ()
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "exit_code": self.exit_code,
            "profile": self.profile.value,
            "strict": self.strict,
            "score": self.score.to_dict(),
            "diagnostics": [d.to_dict() for d in self.diagnostics],
            "stats": dict(self.stats),
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_human(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        lines = [
            f"[{status}] PhEng Compiler ({self.profile.value}, strict={self.strict}) "
            f"- Score: {self.score.overall}/100 "
            f"(errors={self.score.error_count}, warnings={self.score.warning_count}, info={self.score.info_count})"
        ]
        family_scores = ", ".join(f"{k}:{v}" for k, v in self.score.by_family.items())
        lines.append(f"Family scores: {family_scores}")
        if not self.diagnostics:
            lines.append("No diagnostics emitted.")
            return "\n".join(lines)

        lines.append("")
        for diag in self.diagnostics:
            loc = f"L{diag.span.line}:{diag.span.col}"
            lines.append(
                f"- [{diag.severity.value.upper()}] {diag.code} ({diag.family.value}) @ {loc}: {diag.message}"
            )
            if diag.matched_text:
                lines.append(f"  Matched: {diag.matched_text!r}")
            lines.append(f"  Directive: {diag.directive}")
            if diag.suggestions:
                lines.append(f"  Suggestions: {' | '.join(diag.suggestions)}")
        return "\n".join(lines)
