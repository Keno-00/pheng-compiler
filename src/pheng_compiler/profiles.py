"""Context profiles tuning rule severities and structural thresholds."""

from __future__ import annotations

from dataclasses import dataclass, field

from pheng_compiler.models import JoosSpeechStyle, ProfileName, Severity

_NON_ACADEMIC_OVERRIDES: dict[str, Severity | None] = {
    "ACAD001": None,
    "ACAD002": None,
    "ACAD003": None,
    "ACAD004": None,
    "ACAD005": None,
}


@dataclass(frozen=True, slots=True)
class ProfileConfig:
    """Severity overrides and pragmatic/discourse thresholds for a register profile."""

    name: ProfileName
    description: str
    severity_overrides: dict[str, Severity | None] = field(default_factory=dict)
    max_imperative_ratio: float = 0.45
    min_sentence_len_for_anchor: int = 26
    max_bullet_streak: int = 5
    joos_style: JoosSpeechStyle = JoosSpeechStyle.CONSULTATIVE
    matatag_text_type: str = "Informational / Transactional"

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
        severity_overrides={
            **_NON_ACADEMIC_OVERRIDES,
            "DISC006": None,
            "PRAG004": None,
            "COH001": Severity.INFO,
            "MECH005": Severity.INFO,
        },
        max_imperative_ratio=0.45,
        min_sentence_len_for_anchor=26,
        max_bullet_streak=5,
        joos_style=JoosSpeechStyle.CONSULTATIVE,
        matatag_text_type="Informational & Conversational Advisory",
    ),
    ProfileName.FORMAL: ProfileConfig(
        name=ProfileName.FORMAL,
        description=(
            "Formal Philippine English for official correspondence, advisories, "
            "memos, and executive communication."
        ),
        severity_overrides={
            **_NON_ACADEMIC_OVERRIDES,
            "PRAG003": Severity.WARNING,
            "DISC003": Severity.WARNING,
            "DISC006": Severity.WARNING,
            "LEX004": Severity.ERROR,
            "LEX005": Severity.ERROR,
            "LEX006": Severity.ERROR,
            "LEX008": Severity.ERROR,
            "MECH005": Severity.WARNING,
        },
        max_imperative_ratio=0.30,
        min_sentence_len_for_anchor=24,
        max_bullet_streak=4,
        joos_style=JoosSpeechStyle.FORMAL,
        matatag_text_type="Transactional (Official Correspondence & Advisories)",
    ),
    ProfileName.TECHNICAL: ProfileConfig(
        name=ProfileName.TECHNICAL,
        description=(
            "Standard PhEng for developer, engineering, and troubleshooting guidance "
            "where concise procedural steps are expected."
        ),
        severity_overrides={
            **_NON_ACADEMIC_OVERRIDES,
            "DISC001": None,
            "DISC005": None,
            "DISC006": None,
            "PRAG003": None,
            "PRAG004": None,
            "PRAG005": None,
            "LEX002": None,
            "MECH005": None,
        },
        max_imperative_ratio=0.75,
        min_sentence_len_for_anchor=32,
        max_bullet_streak=7,
        joos_style=JoosSpeechStyle.CONSULTATIVE,
        matatag_text_type="Transactional / Procedural & Technical",
    ),
    ProfileName.ACADEMIC: ProfileConfig(
        name=ProfileName.ACADEMIC,
        description=(
            "Philippine university thesis and dissertation Standard PhEng, honoring "
            "documented local thesis conventions while enforcing stance and register rigor."
        ),
        severity_overrides={
            "PRAG003": Severity.ERROR,
            "PRAG004": None,
            "DISC003": Severity.WARNING,
            "DISC006": Severity.WARNING,
            "LEX003": Severity.WARNING,
            "LEX004": Severity.ERROR,
            "LEX005": Severity.ERROR,
            "LEX006": Severity.ERROR,
            "LEX008": Severity.ERROR,
            "ACAD003": None,
            "ACAD005": None,
            "LANG001": None,
            "MECH005": Severity.WARNING,
        },
        max_imperative_ratio=0.20,
        min_sentence_len_for_anchor=24,
        max_bullet_streak=3,
        joos_style=JoosSpeechStyle.FORMAL,
        matatag_text_type="Informational (Academic / SHS & University Thesis)",
    ),
    ProfileName.ACADEMIC_INTL: ProfileConfig(
        name=ProfileName.ACADEMIC_INTL,
        description=(
            "Philippine academic English tuned for international peer-reviewed journals, "
            "filtering localized thesis connectors, false friends, and strict informality leakage."
        ),
        severity_overrides={
            "PRAG003": Severity.ERROR,
            "PRAG004": None,
            "PRAG005": Severity.ERROR,
            "DISC003": Severity.WARNING,
            "DISC006": Severity.ERROR,
            "LEX003": Severity.WARNING,
            "LEX004": Severity.ERROR,
            "LEX005": Severity.ERROR,
            "LEX006": Severity.ERROR,
            "LEX008": Severity.ERROR,
            "LEX009": Severity.ERROR,
            "TENSE006": Severity.ERROR,
            "TENSE007": Severity.ERROR,
            "ACAD001": Severity.ERROR,
            "ACAD002": Severity.ERROR,
            "ACAD003": Severity.WARNING,
            "ACAD004": Severity.ERROR,
            "ACAD005": Severity.WARNING,
            "LANG001": None,
            "MECH005": Severity.WARNING,
        },
        max_imperative_ratio=0.20,
        min_sentence_len_for_anchor=24,
        max_bullet_streak=3,
        joos_style=JoosSpeechStyle.FORMAL,
        matatag_text_type="Informational (International Peer-Reviewed Academic)",
    ),
    ProfileName.TERSE: ProfileConfig(
        name=ProfileName.TERSE,
        description=(
            "Terse Standard PhEng for presentation slides, UI microcopy, notices, "
            "and graphics labels without paragraph-length prose requirements."
        ),
        severity_overrides={
            **_NON_ACADEMIC_OVERRIDES,
            "AI004": None,
            "AI005": None,
            "AI007": None,
            "DISC001": None,
            "DISC003": None,
            "DISC004": None,
            "DISC005": None,
            "DISC006": None,
            "DISC007": None,
            "DISC008": None,
            "DISC009": None,
            "PRAG003": None,
            "PRAG004": None,
            "PRAG005": None,
            "TENSE001": None,
            "TENSE005": None,
            "TENSE006": None,
            "TENSE007": None,
            "ORG001": None,
            "COH001": None,
            "LANG001": None,
            "MECH001": None,
            "MECH003": None,
            "MECH005": None,
        },
        max_imperative_ratio=1.0,
        min_sentence_len_for_anchor=40,
        max_bullet_streak=20,
        joos_style=JoosSpeechStyle.FROZEN,
        matatag_text_type="Transactional (UI Microcopy, Notices & Slides)",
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
