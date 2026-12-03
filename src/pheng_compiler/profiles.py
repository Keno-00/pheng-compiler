"""Context profiles tuning rule severities and structural thresholds."""

from __future__ import annotations

from dataclasses import dataclass, field

from pheng_compiler.models import ProfileName, Severity


@dataclass(frozen=True, slots=True)
class ProfileConfig:
    """Severity overrides and pragmatic/discourse thresholds for a register profile."""

    name: ProfileName
    description: str
    severity_overrides: dict[str, Severity | None] = field(default_factory=dict)
    max_imperative_ratio: float = 0.45
    min_sentence_len_for_anchor: int = 30
    max_choppy_run: int = 4
    max_bullet_streak: int = 5
    max_em_dash_per_100_words: float = 2.5

    def resolve_severity(self, rule_code: str, default: Severity) -> Severity | None:
        """Return effective severity for rule_code, or None if disabled in this profile."""
        if rule_code in self.severity_overrides:
            return self.severity_overrides[rule_code]
        return default


PROFILES: dict[ProfileName, ProfileConfig] = {
    ProfileName.GENERAL: ProfileConfig(
        name=ProfileName.GENERAL,
        description=(
            "Balanced Standard/Educated Philippine English for everyday assistant "
            "explanations, guidance, and user conversation."
        ),
        severity_overrides={},
        max_imperative_ratio=0.45,
        min_sentence_len_for_anchor=26,
        max_choppy_run=4,
        max_bullet_streak=5,
        max_em_dash_per_100_words=2.5,
    ),
    ProfileName.FORMAL: ProfileConfig(
        name=ProfileName.FORMAL,
        description=(
            "Formal Philippine English for official correspondence, advisories, "
            "memos, and executive communication."
        ),
        severity_overrides={
            "PRAG003": Severity.WARNING,
            "DISC003": Severity.WARNING,
            "LEX004": Severity.ERROR,
        },
        max_imperative_ratio=0.30,
        min_sentence_len_for_anchor=24,
        max_choppy_run=3,
        max_bullet_streak=4,
        max_em_dash_per_100_words=1.8,
    ),
    ProfileName.TECHNICAL: ProfileConfig(
        name=ProfileName.TECHNICAL,
        description=(
            "Standard PhEng for developer, engineering, and troubleshooting guidance "
            "where concise procedural steps are expected."
        ),
        severity_overrides={
            "DISC001": None,
            "PRAG003": None,
            "PRAG004": None,
            "LEX002": None,
        },
        max_imperative_ratio=0.75,
        min_sentence_len_for_anchor=32,
        max_choppy_run=5,
        max_bullet_streak=7,
        max_em_dash_per_100_words=3.0,
    ),
    ProfileName.ACADEMIC: ProfileConfig(
        name=ProfileName.ACADEMIC,
        description=(
            "Scholarly Standard Philippine English for research summaries, "
            "policy briefs, and analytical essays."
        ),
        severity_overrides={
            "PRAG003": Severity.ERROR,
            "PRAG004": None,
            "DISC003": Severity.WARNING,
            "LEX004": Severity.ERROR,
            "LEX003": Severity.WARNING,
        },
        max_imperative_ratio=0.20,
        min_sentence_len_for_anchor=24,
        max_choppy_run=3,
        max_bullet_streak=3,
        max_em_dash_per_100_words=1.5,
    ),
}


def get_profile(name: str | ProfileName) -> ProfileConfig:
    """Resolve a profile name or enum into its ProfileConfig."""
    if isinstance(name, ProfileName):
        return PROFILES[name]
    try:
        enum_val = ProfileName(name.strip().lower())
    except ValueError as exc:
        valid = ", ".join(p.value for p in ProfileName)
        raise ValueError(f"Unknown profile {name!r}. Valid profiles: {valid}") from exc
    return PROFILES[enum_val]
