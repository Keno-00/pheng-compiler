"""Base rule abstraction, shared diagnostic builders, and rule registry."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import Iterable

from pheng_compiler.models import DepEdPillar, Diagnostic, RuleFamily, RuleMetadata, Severity
from pheng_compiler.parser import ProseDocument
from pheng_compiler.profiles import ProfileConfig


class Rule(ABC):
    """Abstract base class for all deterministic PhEng compiler rules."""

    metadata: RuleMetadata

    @abstractmethod
    def check(
        self,
        doc: ProseDocument,
        profile: ProfileConfig,
        severity: Severity,
    ) -> list[Diagnostic]:
        """Evaluate the document and emit deterministic diagnostics."""
        ...

    def make_diagnostic(
        self,
        doc: ProseDocument,
        severity: Severity,
        start: int,
        end: int,
        message: str,
        matched_text: str | None = None,
        suggestions: tuple[str, ...] = (),
        directive: str | None = None,
    ) -> Diagnostic:
        """Build a Diagnostic with exact source Span and rule metadata."""
        span = doc.span_from_offsets(start, end)
        return Diagnostic(
            code=self.metadata.code,
            family=self.metadata.family,
            severity=severity,
            message=message,
            span=span,
            directive=directive or self.metadata.agent_directive,
            matched_text=span.excerpt if matched_text is None else matched_text,
            suggestions=suggestions,
            rule_title=self.metadata.title,
            deped_pillar=self.metadata.deped_pillar,
        )

    def scan_phrase_table(
        self,
        doc: ProseDocument,
        severity: Severity,
        entries: Iterable[tuple[re.Pattern[str], str, tuple[str, ...]]],
        message_template: str,
    ) -> list[Diagnostic]:
        """Scan doc.masked_text with compiled regex entries without duplicating loops."""
        diagnostics: list[Diagnostic] = []
        seen_spans: set[tuple[int, int]] = set()
        for pattern, label, suggestions in entries:
            for match in pattern.finditer(doc.masked_text):
                span_key = (match.start(), match.end())
                if span_key in seen_spans:
                    continue
                seen_spans.add(span_key)
                matched = doc.raw_text[match.start() : match.end()]
                diagnostics.append(
                    self.make_diagnostic(
                        doc=doc,
                        severity=severity,
                        start=match.start(),
                        end=match.end(),
                        message=message_template.format(matched=matched, label=label),
                        matched_text=matched,
                        suggestions=suggestions,
                    )
                )
        return diagnostics


def compile_phrase_patterns(
    items: dict[str, tuple[str, ...]],
) -> tuple[tuple[re.Pattern[str], str, tuple[str, ...]], ...]:
    """Compile a mapping of {phrase: (suggestions...)} into word-boundary regexes."""
    compiled: list[tuple[re.Pattern[str], str, tuple[str, ...]]] = []
    for phrase, suggestions in items.items():
        escaped = re.escape(phrase).replace(r"\ ", r"\s+").replace("'", "['’]")
        pattern = re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])", re.IGNORECASE)
        compiled.append((pattern, phrase, suggestions))
    return tuple(compiled)


class RuleRegistry:
    """Ordered registry of compiler rules indexed by code and family."""

    def __init__(self, rules: Iterable[Rule] = ()) -> None:
        self._rules: dict[str, Rule] = {}
        for rule in rules:
            self.register(rule)

    def register(self, rule: Rule) -> None:
        code = rule.metadata.code
        if not rule.metadata.citations:
            raise ValueError(f"Rule {code} must declare at least one verified citation.")
        if not rule.metadata.deped_competency or not rule.metadata.deped_goal:
            raise ValueError(
                f"Rule {code} must declare non-empty deped_competency and deped_goal."
            )
        if code in self._rules:
            raise ValueError(f"Duplicate rule code registered: {code}")
        self._rules[code] = rule

    def get(self, code: str) -> Rule | None:
        return self._rules.get(code.upper())

    def all_rules(self) -> tuple[Rule, ...]:
        return tuple(self._rules.values())

    def by_family(self, family: RuleFamily) -> tuple[Rule, ...]:
        return tuple(r for r in self._rules.values() if r.metadata.family == family)

    def by_pillar(self, pillar: DepEdPillar) -> tuple[Rule, ...]:
        return tuple(r for r in self._rules.values() if r.metadata.deped_pillar == pillar)
