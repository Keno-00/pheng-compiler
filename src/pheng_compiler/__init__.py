"""pheng-compiler: Deterministic Standard Philippine English prose compiler."""

from pheng_compiler.compiler import PhengCompiler, compile_text
from pheng_compiler.models import (
    CompileResult,
    Diagnostic,
    EvidenceTier,
    ProfileName,
    RuleFamily,
    RuleMetadata,
    ScoreBreakdown,
    Severity,
    Span,
)
from pheng_compiler.rejuicer import RegisterBrief, build_diagnostic_rejuicer, get_register_brief

__all__ = [
    "CompileResult",
    "Diagnostic",
    "EvidenceTier",
    "PhengCompiler",
    "ProfileName",
    "RegisterBrief",
    "RuleFamily",
    "RuleMetadata",
    "ScoreBreakdown",
    "Severity",
    "Span",
    "build_diagnostic_rejuicer",
    "compile_text",
    "get_register_brief",
]

__version__ = "0.6.0"
