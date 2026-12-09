"""pheng-compiler: Deterministic Standard Philippine English prose compiler."""

from pheng_compiler.compiler import PhengCompiler, compile_text
from pheng_compiler.discourse_ast import DiscourseProfile, analyze_discourse
from pheng_compiler.models import (
    CompileResult,
    DepEdPillar,
    DepEdRubricReport,
    DevelopmentPattern,
    Diagnostic,
    EvidenceTier,
    JoosSpeechStyle,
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
    "DepEdPillar",
    "DepEdRubricReport",
    "DevelopmentPattern",
    "Diagnostic",
    "DiscourseProfile",
    "EvidenceTier",
    "JoosSpeechStyle",
    "PhengCompiler",
    "ProfileName",
    "RegisterBrief",
    "RuleFamily",
    "RuleMetadata",
    "ScoreBreakdown",
    "Severity",
    "Span",
    "VoiceDriftReport",
    "analyze_discourse",
    "analyze_voice_drift",
    "build_diagnostic_rejuicer",
    "compile_text",
    "detect_shallow_patches",
    "extract_rewrite_targets",
    "get_register_brief",
]

__version__ = "0.15.0"
