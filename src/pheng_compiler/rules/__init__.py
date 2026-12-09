"""Rule registry assembling all Standard Philippine English & DepEd curriculum rules (51 rules)."""

from __future__ import annotations

from pheng_compiler.rules.academic import RULES as ACAD_RULES
from pheng_compiler.rules.ai_detox import RULES as AI_RULES
from pheng_compiler.rules.base import Rule, RuleRegistry
from pheng_compiler.rules.deped_curriculum import RULES as DEPED_RULES
from pheng_compiler.rules.discourse import RULES as DISC_RULES
from pheng_compiler.rules.lexical import RULES as LEX_RULES
from pheng_compiler.rules.pragmatics import RULES as PRAG_RULES
from pheng_compiler.rules.purity import RULES as PUR_RULES
from pheng_compiler.rules.tense_info import RULES as TENSE_RULES

ALL_RULES: tuple[Rule, ...] = (
    *AI_RULES,
    *PUR_RULES,
    *DISC_RULES,
    *PRAG_RULES,
    *LEX_RULES,
    *TENSE_RULES,
    *ACAD_RULES,
    *DEPED_RULES,
)


def build_default_registry() -> RuleRegistry:
    """Construct the default RuleRegistry containing all 51 strictly cited DepEd-PhEng rules."""
    return RuleRegistry(ALL_RULES)


__all__ = ["ALL_RULES", "Rule", "RuleRegistry", "build_default_registry"]
