"""pheng-compiler: Deterministic Standard Philippine English prose compiler."""

from pheng_compiler.compiler import PhengCompiler, compile_text
from pheng_compiler.models import (
    CompileResult,
    Diagnostic,
    ProfileName,
    RuleFamily,
    RuleMetadata,
    ScoreBreakdown,
    Severity,
    Span,
)

__all__ = [
    "CompileResult",
    "Diagnostic",
    "PhengCompiler",
    "ProfileName",
    "RuleFamily",
    "RuleMetadata",
    "ScoreBreakdown",
    "Severity",
    "Span",
    "compile_text",
]

__version__ = "0.1.0"
