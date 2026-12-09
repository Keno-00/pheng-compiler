"""Thin, zero-dependency JSON-RPC 2.0 MCP server over stdio for pheng-compiler."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from pheng_compiler.blueprints import GENRE_BLUEPRINTS, get_curriculum_map, get_writing_blueprint
from pheng_compiler.compiler import PhengCompiler
from pheng_compiler.models import DepEdPillar, DevelopmentPattern, ProfileName, RuleFamily
from pheng_compiler.rejuicer import build_diagnostic_rejuicer, get_register_brief
from pheng_compiler.session import CompileSession

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "pheng-compiler", "version": "0.16.0"}

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "check_pheng",
        "description": (
            "Compile and validate an AI-generated draft against Strictly Standard / Educated "
            "Philippine English prose rules. Returns deterministic diagnostics, spans, directives, "
            "and alignment scores without mutating the draft."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Draft Markdown or plain-text prose to check."},
                "profile": {
                    "type": "string",
                    "enum": [p.value for p in ProfileName],
                    "default": ProfileName.GENERAL.value,
                    "description": "Register profile: general, formal, technical, terse, academic, or academic-intl.",
                },
                "strict": {
                    "type": "boolean",
                    "default": False,
                    "description": "Promote warnings to errors for strict gating.",
                },
                "disabled_rules": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": [],
                    "description": "Optional list of rule codes to disable.",
                },
                "session_id": {
                    "type": "string",
                    "default": "default",
                    "description": (
                        "Session key for diff-aware anti-shallow-patch checking (AI006) "
                        "and rolling multi-turn momentum tracking."
                    ),
                },
                "reset_session": {
                    "type": "boolean",
                    "default": False,
                    "description": "Clear prior revision history for session_id when starting a new document.",
                },
            },
            "required": ["text"],
        },
    },
    {
        "name": "explain_rule",
        "description": (
            "Return the linguistic basis, rationale, agent directive, and bad/good examples "
            "for a PhEng compiler rule code (e.g., AI001, PUR001, TENSE004)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Rule code to inspect."},
            },
            "required": ["code"],
        },
    },
    {
        "name": "list_rules",
        "description": "List available PhEng compiler rules, optionally filtered by family and profile.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "family": {
                    "type": "string",
                    "enum": [f.value for f in RuleFamily],
                    "description": "Optional rule family filter (AI, PUR, DISC, PRAG, LEX, TENSE, ACAD).",
                },
                "pillar": {
                    "type": "string",
                    "enum": [p.value for p in DepEdPillar],
                    "description": "Optional DepEd Well-Written Text pillar filter (organization, coherence_cohesion, language_use, mechanics).",
                },
                "profile": {
                    "type": "string",
                    "enum": [p.value for p in ProfileName],
                    "default": ProfileName.GENERAL.value,
                    "description": "Profile used to compute effective severity.",
                },
            },
        },
    },
    {
        "name": "get_register_brief",
        "description": (
            "Return the positive Standard Philippine English voice rejuicer (information order, "
            "research-grounded principles, and verified good/bad exemplars) for a profile before drafting."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "string",
                    "enum": [p.value for p in ProfileName],
                    "default": ProfileName.GENERAL.value,
                    "description": "Register profile: general, formal, technical, terse, academic, or academic-intl.",
                },
            },
        },
    },
    {
        "name": "get_writing_blueprint",
        "description": (
            "Return an upstream DepEd-PhEng cognitive writing blueprint specifying Joos speech style, "
            "MATATAG text type, Four Properties of a Well-Written Text, and optional Pattern of Development "
            "or SHS/EAPP Genre moves before drafting."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "string",
                    "enum": [p.value for p in ProfileName],
                    "default": ProfileName.GENERAL.value,
                    "description": "Register profile.",
                },
                "pattern": {
                    "type": "string",
                    "enum": [p.value for p in DevelopmentPattern],
                    "description": "Optional DepEd SHS Pattern of Development.",
                },
                "genre": {
                    "type": "string",
                    "enum": sorted(GENRE_BLUEPRINTS.keys()),
                    "description": "Optional SHS Practical Research / EAPP / Institutional genre blueprint.",
                },
            },
        },
    },
    {
        "name": "get_curriculum_map",
        "description": (
            "Return the DepEd K-12/MATATAG/SHS & CHED curriculum-to-rule knowledge graph grouped by "
            "the Four Properties of a Well-Written Text."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "pillar": {
                    "type": "string",
                    "enum": [p.value for p in DepEdPillar],
                    "description": "Optional DepEd pillar filter.",
                },
                "key_stage": {
                    "type": "string",
                    "description": "Optional key stage or grade filter (e.g., 'KS1', 'KS2', 'KS3', 'SHS', 'G8').",
                },
            },
        },
    },
]

PROMPT_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "deped_pheng_drafting_protocol",
        "description": (
            "Upstream DepEd-Philippine English drafting protocol grounding sentence unity, lexical reiteration, "
            "Joos speech style, and Pattern of Development before writing."
        ),
        "arguments": [
            {"name": "profile", "description": "Target register profile (default: general).", "required": False},
            {"name": "pattern", "description": "Optional DepEd Pattern of Development.", "required": False},
            {"name": "genre", "description": "Optional SHS/EAPP genre (e.g., shs_bound_thesis).", "required": False},
        ],
    },
    {
        "name": "deped_pheng_holistic_revision",
        "description": (
            "Receptive-to-productive four-pillar DepEd revision guide for restructuring failed drafts without synonym patching."
        ),
        "arguments": [
            {"name": "profile", "description": "Target register profile (default: general).", "required": False},
        ],
    },
]


class PhengMcpServer:
    """Session-aware JSON-RPC 2.0 handler exposing pheng-compiler tools over MCP."""

    def __init__(self, compiler: PhengCompiler | None = None) -> None:
        self.compiler = compiler or PhengCompiler()
        self._sessions: dict[str, CompileSession] = {}

    def _get_session(self, session_id: str) -> CompileSession:
        key = session_id.strip() or "default"
        if key not in self._sessions:
            self._sessions[key] = CompileSession(compiler=self.compiler)
        return self._sessions[key]

    def handle_request(self, message: dict[str, Any]) -> dict[str, Any] | None:
        """Process a single JSON-RPC 2.0 request or notification."""
        req_id = message.get("id")
        method = message.get("method")
        params = message.get("params") or {}

        # Notifications have no 'id' and must not produce a response.
        if req_id is None:
            return None

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}, "prompts": {}},
                    "serverInfo": SERVER_INFO,
                }
                return _jsonrpc_ok(req_id, result)

            if method == "ping":
                return _jsonrpc_ok(req_id, {})

            if method == "tools/list":
                return _jsonrpc_ok(req_id, {"tools": TOOL_DEFINITIONS})

            if method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments") or {}
                payload = self._call_tool(tool_name, arguments)
                return _jsonrpc_ok(req_id, payload)

            if method == "prompts/list":
                return _jsonrpc_ok(req_id, {"prompts": PROMPT_DEFINITIONS})

            if method == "prompts/get":
                prompt_name = params.get("name")
                arguments = params.get("arguments") or {}
                return _jsonrpc_ok(req_id, self._get_prompt(prompt_name, arguments))

            return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")
        except ValueError as exc:
            return _jsonrpc_error(req_id, -32602, str(exc))
        except Exception as exc:  # pragma: no cover - defensive boundary
            return _jsonrpc_error(req_id, -32603, f"Internal error: {exc}")

    def _call_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if tool_name == "check_pheng":
            if "text" not in arguments or not isinstance(arguments["text"], str):
                raise ValueError("Missing required string argument 'text'.")
            session_id = str(arguments.get("session_id", "default"))
            session = self._get_session(session_id)
            if bool(arguments.get("reset_session", False)):
                session.reset()
            result = session.compile(
                arguments["text"],
                profile=arguments.get("profile", ProfileName.GENERAL.value),
                strict=bool(arguments.get("strict", False)),
                disabled_rules=arguments.get("disabled_rules", ()),
            )
            structured = result.to_dict()
            momentum_decay = bool(
                result.stats.get("session_momentum", {}).get("momentum_decay", False)
            )
            if not result.passed or result.score.warning_count > 0 or momentum_decay:
                structured["voice_rejuicer"] = build_diagnostic_rejuicer(
                    result.profile, result.diagnostics
                )
            return {
                "content": [{"type": "text", "text": json.dumps(structured, indent=2, ensure_ascii=False)}],
                "structuredContent": structured,
                "isError": False,
            }

        if tool_name == "explain_rule":
            code = arguments.get("code")
            if not isinstance(code, str) or not code.strip():
                raise ValueError("Missing required string argument 'code'.")
            meta = self.compiler.explain_rule(code)
            if meta is None:
                return {
                    "content": [{"type": "text", "text": f"Unknown rule code: {code}"}],
                    "isError": True,
                }
            data = meta.to_dict()
            return {
                "content": [{"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}],
                "structuredContent": data,
                "isError": False,
            }

        if tool_name == "list_rules":
            rows = self.compiler.list_rules(
                family=arguments.get("family"),
                pillar=arguments.get("pillar"),
                profile=arguments.get("profile", ProfileName.GENERAL.value),
            )
            payload = {"rules": rows}
            return {
                "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                "structuredContent": payload,
                "isError": False,
            }

        if tool_name == "get_register_brief":
            profile_arg = arguments.get("profile", ProfileName.GENERAL.value)
            brief_data = get_register_brief(profile_arg).to_dict()
            return {
                "content": [{"type": "text", "text": json.dumps(brief_data, indent=2, ensure_ascii=False)}],
                "structuredContent": brief_data,
                "isError": False,
            }

        if tool_name == "get_writing_blueprint":
            bp = get_writing_blueprint(
                profile=arguments.get("profile", ProfileName.GENERAL.value),
                pattern=arguments.get("pattern"),
                genre=arguments.get("genre"),
            )
            return {
                "content": [{"type": "text", "text": json.dumps(bp, indent=2, ensure_ascii=False)}],
                "structuredContent": bp,
                "isError": False,
            }

        if tool_name == "get_curriculum_map":
            cmap = get_curriculum_map(
                self.compiler,
                pillar=arguments.get("pillar"),
                key_stage=arguments.get("key_stage"),
            )
            return {
                "content": [{"type": "text", "text": json.dumps(cmap, indent=2, ensure_ascii=False)}],
                "structuredContent": cmap,
                "isError": False,
            }

        raise ValueError(f"Unknown tool: {tool_name}")

    def _get_prompt(self, prompt_name: Any, arguments: dict[str, Any]) -> dict[str, Any]:
        profile_arg = str(arguments.get("profile") or ProfileName.GENERAL.value)
        if prompt_name == "deped_pheng_drafting_protocol":
            bp = get_writing_blueprint(
                profile=profile_arg,
                pattern=arguments.get("pattern"),
                genre=arguments.get("genre"),
            )
            brief = get_register_brief(profile_arg)
            text = (
                f"Draft in Standard Philippine English using profile `{bp['profile']}` "
                f"(Joos Style: {bp['joos_speech_style']}, Text Type: {bp['matatag_text_type']}).\n"
                + "\n".join(bp["deped_four_pillars"])
                + (
                    f"\nPattern Moves: {json.dumps(bp['pattern_blueprint'], ensure_ascii=False)}"
                    if "pattern_blueprint" in bp
                    else ""
                )
                + (
                    f"\nGenre Blueprint: {json.dumps(bp['genre_blueprint'], ensure_ascii=False)}"
                    if "genre_blueprint" in bp
                    else ""
                )
                + f"\nTarget Exemplar: {brief.exemplar_good}"
            )
            return {
                "description": "DepEd-PhEng upstream drafting protocol.",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }

        if prompt_name == "deped_pheng_holistic_revision":
            brief = get_register_brief(profile_arg)
            text = (
                f"Revise your draft holistically for Filipino readers under profile `{brief.profile.value}`:\n"
                "1. Organization: one controlling idea per paragraph, one communicative job per sentence.\n"
                "2. Coherence & Cohesion: reiterate key nouns across adjacent sentences, vary transition roles, split cause and effect.\n"
                "3. Language Use: discard hype metaphors, phantom foils, and Taglish; match Joos speech style.\n"
                "4. Mechanics: fix sentence boundaries, SVA, parallelism, bare mandatives, and PHT/metric norms.\n"
                f"Reference Target: {brief.exemplar_good}"
            )
            return {
                "description": "DepEd four-pillar holistic revision guide.",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }

        raise ValueError(f"Unknown prompt: {prompt_name}")


def _jsonrpc_ok(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def run_stdio_server(
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    compiler: PhengCompiler | None = None,
) -> int:
    """Run newline-delimited JSON-RPC 2.0 MCP loop on stdio."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    server = PhengMcpServer(compiler=compiler)

    for raw_line in in_stream:
        line = raw_line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()
            continue

        if isinstance(message, dict):
            resp = server.handle_request(message)
            if resp is not None:
                out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
                out_stream.flush()

    return 0


def main() -> int:
    return run_stdio_server()


if __name__ == "__main__":
    raise SystemExit(main())
