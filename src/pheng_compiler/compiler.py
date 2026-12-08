"""Core PhengCompiler orchestration, deterministic scoring, and gating."""

from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from pheng_compiler.models import (
    CompileResult,
    Diagnostic,
    ProfileName,
    RuleFamily,
    RuleMetadata,
    ScoreBreakdown,
    Severity,
)
from pheng_compiler.parser import parse_document
from pheng_compiler.profiles import ProfileConfig, get_profile
from pheng_compiler.rules import RuleRegistry, build_default_registry
from pheng_compiler.stylometry import analyze_stylometry
from pheng_compiler.syntax import SyntaxAnalyzer, get_syntax_analyzer
from pheng_compiler.voice_model import analyze_voice_drift

_SEVERITY_PENALTIES: dict[Severity, int] = {
    Severity.ERROR: 22,
    Severity.WARNING: 8,
    Severity.INFO: 2,
}

_FAMILY_WEIGHTS: dict[RuleFamily, float] = {
    RuleFamily.AI: 0.14,
    RuleFamily.PUR: 0.18,
    RuleFamily.DISC: 0.12,
    RuleFamily.PRAG: 0.12,
    RuleFamily.LEX: 0.14,
    RuleFamily.TENSE: 0.16,
    RuleFamily.ACAD: 0.14,
}


class PhengCompiler:
    """Deterministic Standard Philippine English prose compiler."""

    def __init__(
        self,
        registry: RuleRegistry | None = None,
        analyzer: SyntaxAnalyzer | None = None,
        backend: str = "builtin",
    ) -> None:
        self.registry = registry or build_default_registry()
        self.analyzer = analyzer or get_syntax_analyzer(backend)

    def compile(
        self,
        text: str,
        *,
        profile: str | ProfileName = ProfileName.GENERAL,
        strict: bool = False,
        disabled_rules: Iterable[str] = (),
    ) -> CompileResult:
        """Analyze text deterministically and return CompileResult without mutating input."""
        profile_cfg: ProfileConfig = get_profile(profile)
        disabled = {code.strip().upper() for code in disabled_rules if code.strip()}

        doc = parse_document(text, analyzer=self.analyzer)
        stylometry = analyze_stylometry(doc)
        doc = replace(doc, stylometry=stylometry)
        voice_drift = analyze_voice_drift(doc)
        doc = replace(doc, voice_drift=voice_drift)
        raw_diagnostics: list[Diagnostic] = []

        for rule in self.registry.all_rules():
            code = rule.metadata.code
            if code in disabled:
                continue
            effective_severity = profile_cfg.resolve_severity(code, rule.metadata.default_severity)
            if effective_severity is None:
                continue
            if strict and effective_severity == Severity.WARNING:
                effective_severity = Severity.ERROR
            raw_diagnostics.extend(rule.check(doc, profile_cfg, effective_severity))

        disc007_rule = self.registry.get("DISC007")
        disc007_sev: Severity | None = None
        if disc007_rule is not None and "DISC007" not in disabled:
            disc007_sev = profile_cfg.resolve_severity("DISC007", disc007_rule.metadata.default_severity)
            if strict and disc007_sev == Severity.WARNING:
                disc007_sev = Severity.ERROR
        momentum_summary: dict[str, object] = {
            "opening_paragraphs": 0,
            "tail_paragraphs": 0,
            "opening_issues": 0,
            "tail_issues": 0,
            "tail_drift_detected": False,
        }
        if disc007_rule is not None and hasattr(disc007_rule, "evaluate_momentum"):
            momentum_summary, momentum_diags = disc007_rule.evaluate_momentum(
                doc, raw_diagnostics, disc007_sev
            )
            raw_diagnostics.extend(momentum_diags)

        ordered = tuple(
            sorted(
                raw_diagnostics,
                key=lambda d: (d.span.start, d.span.end, d.code, d.message),
            )
        )

        score = self._compute_score(ordered)
        passed = score.error_count == 0
        exit_code = 0 if passed else 1

        stats = {
            "blocks": len(doc.blocks),
            "sentences": len(doc.sentences),
            "words": sum(s.word_count for s in doc.sentences),
            "paragraphs": sum(1 for b in doc.blocks if b.kind == "paragraph"),
            "list_items": sum(1 for b in doc.blocks if b.kind == "list_item"),
            "headings": sum(1 for b in doc.blocks if b.kind == "heading"),
            "stylometry": stylometry.to_dict(),
            "voice_drift": voice_drift.to_dict(),
            "momentum": momentum_summary,
        }

        return CompileResult(
            passed=passed,
            exit_code=exit_code,
            profile=profile_cfg.name,
            strict=strict,
            score=score,
            diagnostics=ordered,
            stats=stats,
        )

    def explain_rule(self, code: str) -> RuleMetadata | None:
        """Look up rich metadata for a rule code."""
        rule = self.registry.get(code)
        return rule.metadata if rule is not None else None

    def list_rules(
        self,
        *,
        family: str | RuleFamily | None = None,
        profile: str | ProfileName | None = None,
    ) -> list[dict[str, object]]:
        """List registered rules, optionally filtered by family and annotated with profile severity."""
        fam_filter: RuleFamily | None = None
        if family is not None:
            fam_filter = family if isinstance(family, RuleFamily) else RuleFamily(family.strip().upper())

        profile_cfg = get_profile(profile) if profile is not None else None
        rows: list[dict[str, object]] = []
        for rule in self.registry.all_rules():
            meta = rule.metadata
            if fam_filter is not None and meta.family != fam_filter:
                continue
            effective = (
                profile_cfg.resolve_severity(meta.code, meta.default_severity)
                if profile_cfg is not None
                else meta.default_severity
            )
            row = meta.to_dict()
            row["effective_severity"] = effective.value if effective is not None else "disabled"
            rows.append(row)
        return rows

    def _compute_score(self, diagnostics: tuple[Diagnostic, ...]) -> ScoreBreakdown:
        by_family_penalties: dict[RuleFamily, int] = {fam: 0 for fam in RuleFamily}
        error_count = 0
        warning_count = 0
        info_count = 0

        for diag in diagnostics:
            if diag.severity == Severity.ERROR:
                error_count += 1
            elif diag.severity == Severity.WARNING:
                warning_count += 1
            else:
                info_count += 1
            by_family_penalties[diag.family] += _SEVERITY_PENALTIES[diag.severity]

        by_family_scores: dict[str, int] = {}
        weighted_sum = 0.0
        for fam in RuleFamily:
            fam_score = max(0, 100 - by_family_penalties[fam])
            by_family_scores[fam.value] = fam_score
            weighted_sum += fam_score * _FAMILY_WEIGHTS[fam]

        overall = max(0, min(100, round(weighted_sum)))
        return ScoreBreakdown(
            overall=overall,
            by_family=by_family_scores,
            error_count=error_count,
            warning_count=warning_count,
            info_count=info_count,
        )


def compile_text(
    text: str,
    *,
    profile: str | ProfileName = ProfileName.GENERAL,
    strict: bool = False,
    disabled_rules: Iterable[str] = (),
    backend: str = "builtin",
) -> CompileResult:
    """Convenience function to compile prose text with default rule registry."""
    compiler = PhengCompiler(backend=backend)
    return compiler.compile(
        text,
        profile=profile,
        strict=strict,
        disabled_rules=disabled_rules,
    )
