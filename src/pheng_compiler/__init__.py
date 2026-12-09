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
from pheng_compiler.session import CompileSession, detect_shallow_patches, extract_rewrite_targets
from pheng_compiler.voice_model import VoiceDriftReport, analyze_voice_drift

__all__ = [
    "CompileResult",
    "CompileSession",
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
    "VoiceDriftReport",
    "analyze_voice_drift",
    "build_diagnostic_rejuicer",
    "compile_text",
    "detect_shallow_patches",
    "extract_rewrite_targets",
    "get_register_brief",
]

__version__ = "0.12.0"
