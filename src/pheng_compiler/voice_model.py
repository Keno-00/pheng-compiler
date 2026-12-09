"""Zero-dependency corpus-calibrated statistical PhEng-vs-AI voice drift model."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from importlib import resources
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pheng_compiler.parser import ProseDocument

_EM_DASH_RE = re.compile(r"—|--")
_TRAILING_BENEFIT_RE = re.compile(
    r"(?:,\s+(?:allowing|enabling|ensuring|helping|empowering|fostering|boosting|maximizing|"
    r"minimizing|streamlining|eliminating|enhancing|strengthening|transforming|unlocking|"
    r"augmenting|driving|delivering|bridging|paving)\b"
    r"|\bwhile\s+(?:allowing|enabling|ensuring|helping|providing|delivering|driving|creating|"
    r"maintaining|preserving|reducing|improving|building|keeping)\b"
    r"|,\s+which\s+(?:allows?|enables?|ensures?|helps?|leads?\s+to|results?\s+in|creates?|"
    r"drives?|boosts?|enhances?|streamlines?|empowers?|fosters?|protects?|preserves?)\b"
    r"|\bthereby\s+[a-z]{4,}ing\b"
    r"|\bso\s+(?:that\s+)?(?:[a-z]+\s+){1,3}(?:can|could|may)\s+[a-z]+\b)",
    re.IGNORECASE,
)
_CHAT_PRONOUN_RE = re.compile(
    r"\b(?:you|your|yourself|let['’]s|here\s+are\s+\d+)\b",
    re.IGNORECASE,
)
_FORMAL_PHENG_CONNECTOR_RE = re.compile(
    r"\b(?:according\s+to|pursuant\s+to|however|consequently|therefore|thus|as\s+a\s+result|"
    r"additionally|in\s+addition|furthermore|moreover|accordingly|specifically|in\s+terms\s+of|"
    r"as\s+well\s+as|already|currently|previously|respectively|particularly)\b",
    re.IGNORECASE,
)
_DENSE_HYPHEN_RE = re.compile(r"\b[a-z]{2,}(?:-[a-z]{2,}){1,2}\b", re.IGNORECASE)
_VOICE_COMPRESSED_SUFFIXES: tuple[str, ...] = (
    "-aware", "-backed", "-calibrated", "-driven", "-aligned", "-oriented", "-focused",
    "-style", "-powered", "-enabled", "-tuned", "-centric", "-specific", "-ready",
    "-verified", "-guided", "-dependency", "-first", "-grade", "-free", "-native",
    "-overrepresented", "-parallelism",
)
_VOICE_PAREN_RE = re.compile(r"\(([^()\n]{6,260})\)")
_VOICE_CIT_RE = re.compile(r"(?:\b(?:19|20)\d{2}\b|\bet\s+al\.|\bUTC[+-]\d|\bPHT\b)", re.IGNORECASE)
_WEAK_ENDING_ADVERBS: frozenset[str] = frozenset(
    {
        "faster", "better", "easier", "smarter", "quicker", "easily", "quickly",
        "seamlessly", "effortlessly", "effectively", "efficiently", "confidently",
        "safely", "smoothly", "instantly", "immediately", "quietly", "head-on",
    }
)

_OVERLOADED_ENUM_TAIL_RE = re.compile(
    r"(?:,\s+[^\s,.;:!?\n][^,.;:!?\n]{0,34}){2,},\s+and\s+[^\s,.;:!?\n][^,.;:!?\n]{0,34}(,\s+and\s+[^.!?\n]{12,})",
    re.IGNORECASE,
)

FEATURE_NAMES: tuple[str, ...] = (
    "nominal_end_weight_ratio",
    "weak_verb_adv_ending_ratio",
    "trailing_benefit_per_100",
    "nominal_compression_per_100",
    "em_dash_per_100",
    "colon_reveal_per_100",
    "tricolon_per_100",
    "antithesis_per_100",
    "rlhf_buzzword_per_100",
    "excl_or_rhet_q_per_100",
    "chat_pronoun_per_100",
    "formal_pheng_connector_per_100",
    "passive_institutional_ratio",
    "low_cv_flag",
    "low_entropy_flag",
    "lexical_reiteration_ratio",
    "mean_sv_clarity",
    "transition_role_diversity",
    "clause_structure_balance",
    "clean_enumeration_ratio",
)


@dataclass(frozen=True, slots=True)
class VoiceDriftReport:
    """Auditable statistical PhEng-vs-AI voice drift summary."""

    ai_voice_probability: float
    pheng_alignment: int
    top_ai_signals: tuple[str, ...]
    top_pheng_signals: tuple[str, ...]
    features: dict[str, float]
    body_word_count: int
    body_sentence_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "ai_voice_probability": round(self.ai_voice_probability, 3),
            "pheng_alignment": self.pheng_alignment,
            "top_ai_signals": list(self.top_ai_signals),
            "top_pheng_signals": list(self.top_pheng_signals),
            "features": {k: round(v, 3) for k, v in self.features.items()},
        }


def extract_voice_features(doc: ProseDocument) -> dict[str, float]:
    """Extract 20 structural, syntactic, DepEd-discourse, and distributional features from body paragraphs."""
    from pheng_compiler.discourse_ast import analyze_discourse
    from pheng_compiler.stylometry import analyze_stylometry

    stylometry = doc.stylometry if doc.stylometry is not None else analyze_stylometry(doc)
    discourse = doc.discourse if doc.discourse is not None else analyze_discourse(doc)
    para_blocks = [b for b in doc.blocks if b.kind == "paragraph"]
    para_sents = [s for s in doc.sentences if doc.blocks[s.block_index].kind == "paragraph"]
    body_words = max(1, stylometry.body_word_count)
    n_sents = len(para_sents)

    nominal_ends = 0
    weak_verb_adv_ends = 0
    excl_or_q = 0
    total_chains = 0
    passive_chains = 0

    for sent in para_sents:
        if sent.is_question or "!" in sent.text:
            excl_or_q += 1
        total_chains += len(sent.verb_chains)
        passive_chains += sum(1 for vc in sent.verb_chains if "passive" in vc.tense_aspect)

        alpha_toks = [t for t in sent.tokens if t.text and t.text[0].isalnum()]
        if not alpha_toks:
            continue
        last_tok = alpha_toks[-1]
        if last_tok.lower in _WEAK_ENDING_ADVERBS or last_tok.pos_hint in {
            "VBP", "VBD", "VBG", "ADV", "ADV_ASP", "AUX", "MODAL",
        }:
            weak_verb_adv_ends += 1
        elif last_tok.pos_hint in {"OTHER", "NUM", "ADJ"}:
            nominal_ends += 1

    body_text = "\n".join(doc.masked_text[b.start : b.end] for b in para_blocks)
    raw_body_text = "\n".join(doc.raw_text[b.start : b.end] for b in para_blocks)
    trailing_benefits = len(_TRAILING_BENEFIT_RE.findall(body_text))
    dense_hyphens = sum(
        1
        for m in _DENSE_HYPHEN_RE.finditer(body_text)
        if m.group(0).lower().endswith(_VOICE_COMPRESSED_SUFFIXES)
        or m.group(0).count("-") >= 2
    )
    cargo_parens = 0
    for pm in _VOICE_PAREN_RE.finditer(raw_body_text):
        inner = pm.group(1).strip()
        if _VOICE_CIT_RE.search(inner):
            continue
        if len([x for x in inner.split(",") if x.strip()]) >= 4 or len(re.findall(r"[A-Za-z0-9]+", inner)) >= 12:
            cargo_parens += 1
    nominal_compression = dense_hyphens + (cargo_parens * 2)
    em_dashes = len(_EM_DASH_RE.findall(body_text))
    chat_pronouns = len(_CHAT_PRONOUN_RE.findall(body_text))
    formal_connectors = len(_FORMAL_PHENG_CONNECTOR_RE.findall(body_text))

    per100 = 100.0 / body_words
    low_cv = 1.0 if (n_sents >= 5 and stylometry.sentence_length_cv < 0.22) else 0.0
    low_ent = 1.0 if (n_sents >= 5 and stylometry.opener_entropy < 0.75) else 0.0
    overloaded_enums = sum(1 for s in para_sents if _OVERLOADED_ENUM_TAIL_RE.search(s.text))
    sv_clarity = 1.0 / (1.0 + max(0.0, discourse.mean_sv_distance - 4.0) / 8.0)
    clean_enum_ratio = max(0.0, 1.0 - ((cargo_parens + overloaded_enums) / max(1, n_sents)))

    return {
        "nominal_end_weight_ratio": (nominal_ends / n_sents) if n_sents else 0.0,
        "weak_verb_adv_ending_ratio": (weak_verb_adv_ends / n_sents) if n_sents else 0.0,
        "trailing_benefit_per_100": trailing_benefits * per100,
        "nominal_compression_per_100": nominal_compression * per100,
        "em_dash_per_100": em_dashes * per100,
        "colon_reveal_per_100": len(stylometry.dramatic_colon_matches) * per100,
        "tricolon_per_100": stylometry.tricolon_per_100_words,
        "antithesis_per_100": len(stylometry.antithesis_matches) * per100,
        "rlhf_buzzword_per_100": stylometry.ai_buzzword_per_100_words,
        "excl_or_rhet_q_per_100": excl_or_q * per100,
        "chat_pronoun_per_100": chat_pronouns * per100,
        "formal_pheng_connector_per_100": formal_connectors * per100,
        "passive_institutional_ratio": (passive_chains / total_chains) if total_chains else 0.0,
        "low_cv_flag": low_cv,
        "low_entropy_flag": low_ent,
        "lexical_reiteration_ratio": discourse.lexical_reiteration_ratio,
        "mean_sv_clarity": sv_clarity,
        "transition_role_diversity": discourse.transition_role_diversity,
        "clause_structure_balance": discourse.clause_structure_balance,
        "clean_enumeration_ratio": clean_enum_ratio,
    }


_CACHED_MODEL: dict[str, Any] | None = None


def load_voice_weights() -> dict[str, Any]:
    """Load corpus-calibrated logistic weights packaged in pheng_compiler/data/voice_weights.json."""
    global _CACHED_MODEL
    if _CACHED_MODEL is None:
        data_file = resources.files("pheng_compiler.data").joinpath("voice_weights.json")
        _CACHED_MODEL = json.loads(data_file.read_text(encoding="utf-8"))
    return _CACHED_MODEL


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-min(z, 60.0)))
    ez = math.exp(max(z, -60.0))
    return ez / (1.0 + ez)


def analyze_voice_drift(doc: ProseDocument) -> VoiceDriftReport:
    """Score a ProseDocument against the calibrated Human PhEng vs. Raw LLM statistical model."""
    from pheng_compiler.stylometry import analyze_stylometry

    stylometry = doc.stylometry if doc.stylometry is not None else analyze_stylometry(doc)
    features = extract_voice_features(doc)
    model = load_voice_weights()

    means: dict[str, float] = model["means"]
    stds: dict[str, float] = model["stds"]
    weights: dict[str, float] = model["weights"]
    bias: float = float(model["bias"])

    contributions: dict[str, float] = {}
    logit = bias
    for name in FEATURE_NAMES:
        val = features[name]
        mean = float(means.get(name, 0.0))
        std = float(stds.get(name, 1.0)) or 1.0
        z = (val - mean) / std
        contrib = float(weights.get(name, 0.0)) * z
        contributions[name] = contrib
        logit += contrib

    ai_prob = _sigmoid(logit)
    pheng_alignment = max(0, min(100, round((1.0 - ai_prob) * 100)))

    ai_ranked = sorted(
        ((k, v) for k, v in contributions.items() if v > 0.15),
        key=lambda item: item[1],
        reverse=True,
    )
    pheng_ranked = sorted(
        ((k, v) for k, v in contributions.items() if v < -0.15),
        key=lambda item: item[1],
    )

    return VoiceDriftReport(
        ai_voice_probability=ai_prob,
        pheng_alignment=pheng_alignment,
        top_ai_signals=tuple(k for k, _ in ai_ranked[:3]),
        top_pheng_signals=tuple(k for k, _ in pheng_ranked[:3]),
        features=features,
        body_word_count=stylometry.body_word_count,
        body_sentence_count=stylometry.body_sentence_count,
    )
