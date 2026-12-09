"""Command-line interface for pheng-compiler."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from pheng_compiler.compiler import PhengCompiler
from pheng_compiler.evaluator import format_curriculum_report, run_curriculum_benchmark
from pheng_compiler.exporter import export_agent_prompt
from pheng_compiler.mcp_server import run_stdio_server
from pheng_compiler.models import DepEdPillar, ProfileName, RuleFamily
from pheng_compiler.rejuicer import build_diagnostic_rejuicer, get_register_brief
from pheng_compiler.session import CompileSession


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pheng",
        description="Deterministic Standard Philippine English (PhEng) prose compiler for AI agents.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    check_p = sub.add_parser("check", help="Check a file or stdin against PhEng prose rules.")
    check_p.add_argument(
        "file",
        nargs="?",
        default="-",
        help="Path to input file, or '-' to read from stdin (default: stdin).",
    )
    check_p.add_argument(
        "--profile",
        choices=[p.value for p in ProfileName],
        default=ProfileName.GENERAL.value,
        help="Context profile tuning pragmatic and discourse strictness.",
    )
    check_p.add_argument(
        "--strict",
        action="store_true",
        help="Promote warnings to errors for strict gating.",
    )
    check_p.add_argument(
        "--format",
        choices=("human", "json"),
        default="human",
        help="Output format (default: human).",
    )
    check_p.add_argument(
        "--disable",
        action="append",
        default=[],
        help="Comma-separated rule codes to disable (may be passed multiple times).",
    )
    check_p.add_argument(
        "--backend",
        choices=("builtin", "spacy"),
        default="builtin",
        help="Syntax analyzer backend (default: builtin).",
    )
    check_p.add_argument(
        "--prev-draft",
        default=None,
        help=(
            "Optional path to the previous failed draft; enables diff-aware AI006 "
            "shallow synonym-patch detection."
        ),
    )

    explain_p = sub.add_parser("explain", help="Explain the linguistic basis and directive for a rule.")
    explain_p.add_argument("code", help="Rule code (e.g., AI001, PUR001, TENSE004).")
    explain_p.add_argument(
        "--format",
        choices=("human", "json"),
        default="human",
        help="Output format (default: human).",
    )

    rules_p = sub.add_parser("rules", help="List available PhEng compiler rules.")
    rules_p.add_argument(
        "--family",
        choices=[f.value for f in RuleFamily],
        default=None,
        help="Filter rules by family.",
    )
    rules_p.add_argument(
        "--pillar",
        choices=[p.value for p in DepEdPillar],
        default=None,
        help="Filter rules by DepEd Well-Written Text pillar.",
    )
    rules_p.add_argument(
        "--profile",
        choices=[p.value for p in ProfileName],
        default=ProfileName.GENERAL.value,
        help="Show effective severity for the given profile.",
    )
    rules_p.add_argument(
        "--format",
        choices=("human", "json"),
        default="human",
        help="Output format (default: human).",
    )

    brief_p = sub.add_parser(
        "brief",
        help="Show the positive Standard PhEng voice rejuicer brief for a profile.",
    )
    brief_p.add_argument(
        "--profile",
        choices=[p.value for p in ProfileName],
        default=ProfileName.GENERAL.value,
        help="Target register profile (default: general).",
    )
    brief_p.add_argument(
        "--format",
        choices=("human", "json"),
        default="human",
        help="Output format (default: human).",
    )

    sub.add_parser("serve-mcp", help="Run the thin stdio MCP server for AI agents.")

    export_p = sub.add_parser(
        "export-prompt",
        help="Export synchronized DepEd-PhEng agent prompts or skills directly from the live registry.",
    )
    export_p.add_argument(
        "--target",
        choices=("system", "agents-md", "skill", "cursor"),
        default="system",
        help="Target integration format (default: system).",
    )
    export_p.add_argument(
        "--profile",
        choices=[p.value for p in ProfileName],
        default=ProfileName.GENERAL.value,
        help="Default register profile anchor (default: general).",
    )

    eval_p = sub.add_parser(
        "eval",
        help="Run the built-in DepEd-PhEng KS1-4 & SHS bound thesis curriculum benchmark suite.",
    )
    eval_p.add_argument(
        "--format",
        choices=("human", "json"),
        default="human",
        help="Output format (default: human).",
    )
    return parser


def _parse_disabled(raw_flags: list[str]) -> list[str]:
    codes: list[str] = []
    for item in raw_flags:
        for part in item.split(","):
            stripped = part.strip()
            if stripped:
                codes.append(stripped)
    return codes


def _read_input_text(file_arg: str) -> str:
    if file_arg == "-":
        return sys.stdin.read()
    path = Path(file_arg)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {file_arg}")
    return path.read_text(encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "serve-mcp":
        return run_stdio_server()

    if args.command == "brief":
        brief = get_register_brief(args.profile)
        if args.format == "json":
            print(json.dumps(brief.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(brief.to_human())
        return 0

    if args.command == "export-prompt":
        print(export_agent_prompt(target=args.target, profile=args.profile), end="")
        return 0

    try:
        compiler = PhengCompiler(backend=getattr(args, "backend", "builtin"))
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.command == "eval":
        report = run_curriculum_benchmark(compiler=compiler)
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(format_curriculum_report(report))
        return 0 if report["summary"]["human_false_positive_rate"] == 0.0 else 1

    if args.command == "check":
        try:
            text = _read_input_text(args.file)
            disabled = _parse_disabled(args.disable)
            if args.prev_draft:
                prev_text = _read_input_text(args.prev_draft)
                session = CompileSession(compiler=compiler)
                session.seed_from_previous_draft(
                    prev_text,
                    profile=args.profile,
                    strict=args.strict,
                    disabled_rules=disabled,
                )
                result = session.compile(
                    text,
                    profile=args.profile,
                    strict=args.strict,
                    disabled_rules=disabled,
                )
            else:
                result = compiler.compile(
                    text,
                    profile=args.profile,
                    strict=args.strict,
                    disabled_rules=disabled,
                )
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.format == "json":
            payload = result.to_dict()
            if not result.passed or result.score.warning_count > 0:
                payload["voice_rejuicer"] = build_diagnostic_rejuicer(
                    result.profile, result.diagnostics
                )
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(result.to_human())
            if not result.passed:
                rejuicer = build_diagnostic_rejuicer(result.profile, result.diagnostics)
                print("")
                print(
                    f"Voice Rejuicer ({rejuicer['profile']}, scope={rejuicer['rewrite_scope']}): "
                    f"{rejuicer['information_order']}"
                )
                for tip in rejuicer.get("targeted_tips", []):
                    print(f"  * {tip}")
                for rule_guard in rejuicer.get("anti_shortcuts", []):
                    print(f"  ! {rule_guard}")
        return result.exit_code

    if args.command == "explain":
        meta = compiler.explain_rule(args.code)
        if meta is None:
            print(f"Error: Unknown rule code {args.code!r}.", file=sys.stderr)
            return 2
        if args.format == "json":
            print(json.dumps(meta.to_dict(), indent=2, ensure_ascii=False))
        else:
            lines = [
                f"{meta.code} [{meta.family.value} | {meta.deped_pillar.value}] - {meta.title} (default: {meta.default_severity.value})",
                f"DepEd Competency: {meta.deped_competency}",
                f"DepEd Goal: {meta.deped_goal}",
                f"Summary: {meta.summary}",
                f"Rationale: {meta.rationale}",
                f"Linguistic basis: {meta.linguistic_basis}",
                f"Evidence tier: {meta.evidence_tier.value}",
                f"Agent directive: {meta.agent_directive}",
            ]
            if meta.citations:
                lines.append("Citations:")
                for cit in meta.citations:
                    lines.append(f"  - {cit}")
            if meta.examples_bad:
                lines.append("Examples (avoid): " + " | ".join(meta.examples_bad))
            if meta.examples_good:
                lines.append("Examples (PhEng): " + " | ".join(meta.examples_good))
            print("\n".join(lines))
        return 0

    if args.command == "rules":
        rows = compiler.list_rules(family=args.family, pillar=args.pillar, profile=args.profile)
        if args.format == "json":
            print(json.dumps(rows, indent=2, ensure_ascii=False))
        else:
            print(f"PhEng Rules (profile={args.profile}, count={len(rows)}):")
            for row in rows:
                print(
                    f"  {row['code']:<8} [{row['family']:<5}|{row['deped_pillar']:<18}] ({row['effective_severity']:<8}) "
                    f"{row['title']}: {row['summary']}"
                )
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
