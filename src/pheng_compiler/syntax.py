"""Pluggable deterministic syntax analyzer for clause and verb-chain extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Token:
    """A single lexical token with offsets relative to the full document."""

    text: str
    lower: str
    start: int
    end: int
    pos_hint: str
    dep: str = ""
    is_finite: bool | None = None


@dataclass(frozen=True, slots=True)
class VerbChain:
    """An extracted finite or non-finite verb chain with tense/aspect classification."""

    text: str
    start: int
    end: int
    auxiliaries: tuple[str, ...]
    head_verb: str
    tense_aspect: str
    has_aspectual_adverb: bool = False


@dataclass(frozen=True, slots=True)
class Clause:
    """A clause slice inside a sentence."""

    text: str
    start: int
    end: int
    subordinator: str | None
    verb_chains: tuple[VerbChain, ...]


@dataclass(frozen=True, slots=True)
class SentenceAnalysis:
    """Structured syntactic summary for a single sentence."""

    tokens: tuple[Token, ...]
    clauses: tuple[Clause, ...]
    verb_chains: tuple[VerbChain, ...]
    is_imperative_opening: bool
    sentence_class: str = "simple"
    subject_verb_distance: int = 0
    opening_transition_role: str = "bare"
    has_comma_splice: bool = False


class SyntaxAnalyzer(Protocol):
    """Protocol implemented by deterministic built-in and optional spaCy backends."""

    def analyze_sentence(self, sentence_text: str, base_offset: int) -> SentenceAnalysis:
        """Analyze one sentence and return tokens, clauses, and verb chains."""
        ...


_WORD_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*|\d+(?:[.,]\d+)*|[^\w\s]")
_CLAUSE_SPLIT_RE = re.compile(
    r"(?:,\s*(?=(?:and|but|or|so|yet|while|whereas|because|since|although|though|even\s+though|if|unless|when|whenever|after|before|until|once|provided\s+that|given\s+that|as\s+long\s+as)\b)"
    r"|\s+(?=(?:because|although|even\s+though|provided\s+that|given\s+that)\b)"
    r"|;\s*)",
    re.IGNORECASE,
)

ASPECTUAL_ADVERBS: frozenset[str] = frozenset(
    {
        "already",
        "still",
        "just",
        "yet",
        "recently",
        "currently",
        "meanwhile",
        "previously",
        "earlier",
        "afterward",
        "afterwards",
        "subsequently",
        "initially",
        "eventually",
        "finally",
        "formerly",
        "lately",
        "now",
        "then",
        "soon",
    }
)

ASPECTUAL_PHRASES: tuple[str, ...] = (
    "so far",
    "by then",
    "prior to",
    "as of now",
    "for the meantime",
    "in the meantime",
    "at the moment",
    "up to now",
)

SUBORDINATORS: tuple[str, ...] = (
    "even though",
    "provided that",
    "given that",
    "as long as",
    "because",
    "although",
    "though",
    "whereas",
    "while",
    "since",
    "unless",
    "until",
    "whenever",
    "when",
    "after",
    "before",
    "once",
    "if",
    "regarding",
    "concerning",
)

MODALS: frozenset[str] = frozenset(
    {"will", "would", "shall", "should", "can", "could", "may", "might", "must"}
)
HAVE_AUX: frozenset[str] = frozenset({"have", "has", "had", "having"})
BE_AUX: frozenset[str] = frozenset({"am", "is", "are", "was", "were", "be", "been", "being"})
DO_AUX: frozenset[str] = frozenset({"do", "does", "did"})
ALL_AUX: frozenset[str] = MODALS | HAVE_AUX | BE_AUX | DO_AUX

# Curated irregular past and past-participle forms (common state-change and action verbs).
IRREGULAR_PAST: frozenset[str] = frozenset(
    {
        "was", "were", "had", "did", "went", "came", "saw", "made", "got", "gave",
        "took", "found", "told", "became", "left", "felt", "put", "brought", "began",
        "kept", "held", "wrote", "stood", "heard", "let", "meant", "set", "met",
        "ran", "paid", "sat", "spoke", "led", "read", "grew", "lost", "fell", "sent",
        "built", "understood", "drew", "broke", "spent", "cut", "rose", "drove",
        "bought", "wore", "chose", "caught", "taught", "sold", "fought", "threw",
        "forgot", "forgave", "hid", "shook", "stole", "swore", "tore", "woke",
        "blew", "flew", "knew", "shot", "struck", "won", "hung", "dug", "stuck",
        "swam", "sang", "rang", "sank", "drank", "shrank", "sprang", "spun", "sought",
    }
)

IRREGULAR_PARTICIPLE: frozenset[str] = frozenset(
    {
        "been", "had", "done", "gone", "come", "seen", "made", "gotten", "got",
        "given", "taken", "found", "told", "become", "left", "felt", "put",
        "brought", "begun", "kept", "held", "written", "stood", "heard", "let",
        "meant", "set", "met", "run", "paid", "sat", "spoken", "led", "read",
        "grown", "lost", "fallen", "sent", "built", "understood", "drawn", "broken",
        "spent", "cut", "risen", "driven", "bought", "worn", "chosen", "caught",
        "taught", "sold", "fought", "thrown", "forgotten", "forgiven", "hidden",
        "shaken", "stolen", "sworn", "torn", "woken", "blown", "flown", "known",
        "shot", "struck", "won", "hung", "dug", "stuck", "swum", "sung", "rung",
        "sunk", "drunk", "shrunk", "sprung", "spun",
    }
)

# Common verbs frequently appearing in event/state-change prose and imperatives.
COMMON_BASE_VERBS: frozenset[str] = frozenset(
    {
        "accept", "add", "adjust", "adopt", "advise", "aim", "allow", "analyze", "anchor", "apply",
        "approve", "arrange", "ask", "assess", "assign", "assist", "attach", "attempt", "attend",
        "avail", "avoid", "balance", "begin", "belong", "bring", "build", "buy", "call", "cancel", "carry", "change",
        "check", "choose", "cite", "clarify", "classify", "clean", "click", "close", "collect", "combine",
        "come", "compare", "complete", "compose", "comprise", "conclude", "confirm", "connect", "consider", "consist", "construct",
        "contact", "continue", "contrast", "contribute", "convert", "coordinate", "copy", "correct", "correlate",
        "create", "cut", "decide", "declare", "decrease", "define", "delete", "deliver",
        "demonstrate", "deploy", "describe", "design", "determine", "develop", "differ", "differentiate",
        "discuss", "display", "distinguish", "distribute", "divide", "download", "draft", "draw",
        "drive", "drop", "edit", "eliminate", "embody", "emit", "emphasize", "employ", "enable", "encourage",
        "end", "endeavor", "ensure", "enter", "establish", "evaluate", "examine", "exceed", "exchange", "exclude", "execute",
        "exhibit", "expand", "expect", "explain", "explore", "export", "expose", "extend", "extract",
        "fail", "file", "fill", "finalize", "find", "finish", "fix", "focus", "follow", "forget",
        "form", "format", "forward", "frame", "front", "gather", "generate", "get", "give", "go",
        "grant", "grow", "guide", "handle", "hear", "help", "hide", "highlight", "hold", "honor",
        "identify", "ignore", "illustrate", "implement", "import", "improve", "include", "increase",
        "indicate", "infer", "inform", "initiate", "input", "insert", "inspect", "install",
        "integrate", "intend", "interpret", "introduce", "investigate", "invite", "issue", "join", "justify",
        "keep", "know", "launch", "lead", "learn", "leave", "lengthen", "let", "limit", "link", "list", "load",
        "locate", "log", "look", "lose", "maintain", "make", "manage", "manifest", "map", "mark", "mask",
        "match", "measure", "meet", "mention", "merge", "migrate", "minimize", "modify",
        "monitor", "move", "name", "narrate", "navigate", "need", "note", "notify", "obtain",
        "offer", "omit", "open", "operate", "optimize", "order", "organize", "outline", "output",
        "override", "pack", "pair", "parse", "pass", "pay", "perform", "permit", "persuade",
        "pick", "place", "plan", "play", "point", "post", "predict", "prepare", "present", "prevent", "print",
        "proceed", "process", "produce", "promote", "prove", "provide", "publish", "pull", "push",
        "put", "query", "quote", "raise", "rank", "reach", "read", "realize", "receive",
        "recognize", "recommend", "record", "recover", "reduce", "refer", "reflect", "refresh",
        "register", "reiterate", "reject", "release", "rely", "remain", "remember", "remove",
        "rename", "render", "repair", "repeat", "replace", "reply", "report", "represent",
        "request", "require", "reserve", "reset", "resolve", "respond", "restart", "restore",
        "restrict", "result", "resume", "retain", "return", "reveal", "review", "revise", "rewrite", "rise",
        "run", "save", "say", "scale", "scan", "schedule", "search", "see", "seek", "select",
        "sell", "send", "separate", "serve", "set", "settle", "shape", "share", "shift", "show",
        "shut", "sign", "signal", "simplify", "skip", "soften", "solve", "sort", "speak",
        "specify", "spend", "split", "stand", "start", "state", "stay", "step", "stop", "store",
        "strengthen", "structure", "submit", "succeed", "suggest", "summarize", "supply", "support",
        "switch", "sync", "synthesize", "take", "talk", "target", "teach", "tell", "test", "thank",
        "think", "throw", "trace", "track", "transfer", "transform", "transition", "translate",
        "transmit", "treat", "trigger", "try", "turn", "understand", "undo", "unify", "unlock",
        "unpack", "update", "upgrade", "upload", "use", "utilize", "validate", "vary", "verify", "view",
        "visit", "wait", "walk", "want", "warn", "watch", "wear", "win", "withdraw", "work",
        "write",
    }
)

# Non-verb words ending in -ed/-ing/-s that must not be misclassified as verbs.
NON_VERB_ED_ING: frozenset[str] = frozenset(
    {
        "deped", "red", "bed", "shed", "sled", "hundred", "naked", "wicked", "sacred",
        "beloved", "ragged", "jagged", "aged", "learned", "blessed", "winged",
        "thing", "something", "anything", "everything", "nothing", "morning",
        "evening", "ring", "king", "wing", "spring", "string", "swing", "bring",
        "during", "according", "regarding", "concerning", "including", "excluding",
        "pending", "following", "meaning", "feeling", "building", "meeting",
        "setting", "training", "warning", "opening", "closing", "beginning",
        "understanding", "funding", "spending", "wedding", "ceiling", "sibling",
        "speed", "seed", "need", "deed", "feed", "weed", "greed", "creed", "indeed",
        "proceed", "succeed", "exceed",
    }
)

DETERMINERS_AND_PREPS: frozenset[str] = frozenset(
    {
        "the", "a", "an", "this", "that", "these", "those", "my", "your", "his",
        "her", "its", "our", "their", "some", "any", "no", "every", "each", "in",
        "on", "at", "by", "for", "with", "without", "within", "from", "of", "into",
        "onto", "upon", "under", "over", "through", "between", "among", "about",
        "across", "against", "around", "beyond", "despite", "toward", "via", "as", "to",
    }
)

_PARTICIPIAL_MODIFIERS: frozenset[str] = frozenset(
    {
        "grounded",
        "based",
        "rooted",
        "educated",
        "built",
        "designed",
        "intended",
        "organized",
        "structured",
        "written",
        "published",
        "compiled",
        "marked",
        "focused",
        "adapted",
        "derived",
        "framed",
        "prepared",
        "developed",
        "created",
        "proposed",
        "conducted",
        "submitted",
        "approved",
        "reviewed",
        "trained",
        "tested",
        "selected",
        "collected",
        "gathered",
        "issued",
        "adopted",
        "used",
        "named",
        "paired",
        "combined",
    }
)
_MODIFIER_PREPOSITIONS: frozenset[str] = frozenset(
    {"in", "on", "from", "for", "by", "around", "across", "to", "with", "at", "of", "during", "under", "through"}
)

_SINGULAR_DET_OR_POSS: frozenset[str] = frozenset(
    {
        "a", "an", "the", "this", "that", "each", "every", "one",
        "my", "your", "his", "her", "its", "our", "their",
    }
)
_PLURAL_QUANTIFIERS: frozenset[str] = frozenset(
    {
        "these", "those", "many", "several", "all", "both", "more", "most", "some", "any", "no",
        "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    }
)
_COPULAR_LINKING_VERBS: frozenset[str] = frozenset(
    {
        "am", "is", "are", "was", "were", "be", "been", "being",
        "remain", "remains", "remained", "seem", "seems", "seemed",
        "become", "becomes", "became", "appear", "appears", "appeared",
        "stay", "stays", "stayed",
    }
)

# Common pre-nominal participial adjectives frequently misread as finite past verbs
# in bare plural/mass NPs or post-verb/conjunction modifier positions.
_COMMON_ATTRIBUTIVE_PARTICIPLES: frozenset[str] = frozenset(
    {
        "abolished", "accepted", "accredited", "adapted", "affected", "aligned", "allocated",
        "amended", "anchored", "annotated", "applied", "approved", "archived", "assigned",
        "attached", "audited", "authorized", "automated", "backed", "based", "batched",
        "boosted", "buried", "cached", "calibrated", "certified", "cited", "clipped",
        "closed", "codified", "combined", "compiled", "completed", "compressed", "computed", "connected",
        "contracted", "curated", "customized", "deployed", "derived", "designated",
        "detailed", "detected", "distributed", "documented", "educated", "embedded", "emitted",
        "enacted", "encrypted", "established", "evaluated", "expanded", "expected",
        "expedited", "extracted", "federated", "filtered", "fixed", "flagged", "flattened", "fragmented",
        "framed", "fronted", "generated", "grounded", "grouped", "hedged", "hosted",
        "identified", "indexed", "influenced", "informed", "institutionalized", "integrated",
        "intended", "isolated", "labeled", "layered", "limited", "linked", "loaded",
        "localized", "managed", "mandated", "marked", "masked", "matched", "measured",
        "mixed", "named", "nested", "normalized", "notarized", "observed", "opened",
        "ordered", "organized", "paired", "parsed", "partitioned", "personalized", "planned",
        "precomputed", "prepared", "pretrained", "proposed", "published", "quantized",
        "queued", "quoted", "recognized", "recommended", "recorded", "regularized",
        "related", "rendered", "replicated", "reported", "requested", "required", "resumed",
        "returned", "revised", "rooted", "saved", "scheduled", "scoped", "selected",
        "shaped", "shared", "signed", "sorted", "stacked", "staged", "standardized",
        "stored", "streamed", "structured", "submitted", "suggested", "suspended", "tagged",
        "tailored", "targeted", "tokenized", "tuned", "unanchored", "uncontextualized",
        "unframed", "unlinked", "unmarked", "updated", "validated", "vectorized", "verified",
        "weighted",
    }
)

# Plural nouns whose base form also exists in COMMON_BASE_VERBS; when immediately
# preceded by an adjective/participle/preposition, treat them as nouns, not finite verbs.
_PLURAL_NOUN_HOMOGRAPHS: frozenset[str] = frozenset(
    {
        "actions", "aspects", "barriers", "cases", "changes", "checks", "claims", "clauses",
        "drafts", "drivers", "elements", "errors", "files", "forms", "frames", "gains",
        "issues", "items", "kinds", "levels", "lines", "lists", "logs", "markers", "means",
        "methods", "metrics", "models", "modules", "needs", "norms", "notes", "options",
        "orders", "parts", "patterns", "plans", "points", "policies", "programs", "projects",
        "records", "reports", "requests", "results", "rules", "scores", "sentences", "shifts", "sources",
        "standards", "states", "steps", "studies", "systems", "terms", "transfers", "transitions", "types", "units",
        "updates", "upgrades", "uses", "values", "warnings", "works",
    }
)
_ADJ_LIKE_SUFFIXES: tuple[str, ...] = (
    "ive", "al", "ic", "ous", "ful", "less", "able", "ible", "ary", "ory", "ent", "ant",
)
_NOUN_BEFORE_USE_WORDS: frozenset[str] = frozenset(
    {
        "language", "data", "land", "water", "energy", "drug", "substance", "device",
        "internet", "media", "classroom", "student", "daily", "regular", "proper",
        "effective", "general", "common", "practical", "public", "personal",
    }
)

SUBJECT_PRONOUNS: frozenset[str] = frozenset({"i", "you", "he", "she", "it", "we", "they"})

_TRANSITION_ROLE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "sequence",
        re.compile(
            r"^(?:to\s+begin\s+with|first(?:ly)?|second(?:ly)?|third(?:ly)?|next|then|"
            r"finally|subsequently|meanwhile|in\s+the\s+meantime|earlier|afterwards?|"
            r"eventually|initially|ultimately)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "additive",
        re.compile(
            r"^(?:additionally|in\s+addition|furthermore|moreover|besides|similarly|likewise|also)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "contrastive",
        re.compile(
            r"^(?:however|nevertheless|nonetheless|conversely|in\s+contrast|"
            r"on\s+the\s+other\s+hand|on\s+the\s+contrary|instead|otherwise)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "resultative",
        re.compile(
            r"^(?:consequently|therefore|thus|accordingly|hence|as\s+a\s+result|"
            r"for\s+this\s+reason)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "exemplifying",
        re.compile(
            r"^(?:for\s+example|for\s+instance|specifically|in\s+particular|notably|"
            r"to\s+illustrate|namely)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "concessive",
        re.compile(
            r"^(?:admittedly|granted\s+that|although|even\s+though|though|even\s+if|"
            r"despite|in\s+spite\s+of)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "emphatic",
        re.compile(
            r"^(?:indeed|certainly|crucially|importantly|"
            r"it\s+is\s+(?:important|worth)\s+(?:to\s+note|noting)\s+that)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "summary",
        re.compile(
            r"^(?:in\s+conclusion|to\s+summarize|in\s+summary|overall|altogether)\b",
            re.IGNORECASE,
        ),
    ),
)

_INTRO_PREPOSITIONS: frozenset[str] = frozenset(
    {
        "in", "on", "at", "by", "for", "with", "without", "within", "from", "of", "into",
        "onto", "upon", "under", "over", "through", "between", "among", "about", "across",
        "against", "around", "beyond", "despite", "toward", "via", "as", "to",
    }
)
_COMMA_SPLICE_PRONOUN_RE = re.compile(
    r",\s+(he|she|it|they|we|i|you|this|that|these|those|there)\s+"
    r"(is|are|was|were|has|have|had|will|would|can|could|may|might|must|should|"
    r"do|does|did|[a-z]{3,}(?:s|ed))\b",
    re.IGNORECASE,
)


def classify_opening_transition_role(sentence_text: str) -> str:
    """Classify the DepEd Grade 8/SHS logical role of a sentence's opening connector."""
    stripped = sentence_text.lstrip()
    for role, pattern in _TRANSITION_ROLE_PATTERNS:
        if pattern.match(stripped):
            return role
    return "bare"


def _is_past_form(word: str) -> bool:
    if word in IRREGULAR_PAST:
        return True
    if word in NON_VERB_ED_ING:
        return False
    return len(word) > 3 and word.endswith("ed")


def _is_participle_form(word: str) -> bool:
    if word in IRREGULAR_PARTICIPLE or word in IRREGULAR_PAST:
        return True
    if word in NON_VERB_ED_ING:
        return False
    return len(word) > 3 and word.endswith("ed")


def _is_ing_form(word: str) -> bool:
    if word in NON_VERB_ED_ING:
        return False
    return len(word) > 4 and word.endswith("ing")


def _is_present_verb_form(word: str, prev_lower: str | None) -> bool:
    if word in ALL_AUX or word in DETERMINERS_AND_PREPS:
        return False
    if word in COMMON_BASE_VERBS:
        return prev_lower not in {"the", "a", "an", "this", "that", "these", "those", "my", "your", "our", "their"}
    if word in NON_VERB_ED_ING:
        return False
    if word.endswith("s") and not word.endswith(("ss", "us", "is", "ous", "ics")):
        stem = word[:-1]
        if stem in COMMON_BASE_VERBS:
            return prev_lower not in {"the", "a", "an", "this", "that", "my", "your", "our", "their"}
        if word.endswith("es") and word[:-2] in COMMON_BASE_VERBS:
            return prev_lower not in {"the", "a", "an", "this", "that", "my", "your", "our", "their"}
        if word.endswith("ies") and len(word) > 4 and (word[:-3] + "y") in COMMON_BASE_VERBS:
            return prev_lower not in {"the", "a", "an", "this", "that", "my", "your", "our", "their"}
    return False


def _classify_pos_hint(word: str, prev_lower: str | None) -> str:
    if not word[0].isalpha():
        return "NUM" if word[0].isdigit() else "PUNCT"
    if word in MODALS:
        return "MODAL"
    if word in HAVE_AUX | BE_AUX | DO_AUX:
        return "AUX"
    if word in ASPECTUAL_ADVERBS:
        return "ADV_ASP"
    if _is_ing_form(word):
        return "VBG"
    if _is_past_form(word):
        return "VBD"
    if _is_participle_form(word):
        return "VBN"
    if _is_present_verb_form(word, prev_lower):
        return "VBP"
    if word.endswith("ly") and len(word) > 4:
        return "ADV"
    return "OTHER"


def _classify_verb_chain(auxiliaries: list[str], head_word: str) -> str:
    """Map an auxiliary list + head verb into a tense/aspect category."""
    if not auxiliaries:
        if _is_past_form(head_word):
            return "past_simple"
        if _is_ing_form(head_word):
            return "participle_progressive"
        return "present_simple"

    first = auxiliaries[0]
    has_have = any(a in HAVE_AUX for a in auxiliaries)
    has_be = any(a in BE_AUX for a in auxiliaries)

    if first in {"will", "shall"}:
        if has_have and has_be and _is_ing_form(head_word):
            return "future_perfect_progressive"
        if has_have:
            return "future_perfect"
        if has_be and _is_ing_form(head_word):
            return "future_progressive"
        return "future_simple"

    if first in MODALS:
        if has_have:
            return "modal_perfect"
        if has_be and _is_ing_form(head_word):
            return "modal_progressive"
        return "modal_simple"

    if first in {"have", "has"}:
        if "been" in auxiliaries and _is_ing_form(head_word):
            return "present_perfect_progressive"
        if "been" in auxiliaries and _is_participle_form(head_word):
            return "present_perfect_passive"
        return "present_perfect"

    if first == "had":
        if "been" in auxiliaries and _is_ing_form(head_word):
            return "past_perfect_progressive"
        if "been" in auxiliaries and _is_participle_form(head_word):
            return "past_perfect_passive"
        return "past_perfect"

    if first in {"am", "is", "are"}:
        if _is_ing_form(head_word):
            return "present_progressive"
        if _is_participle_form(head_word):
            return "present_passive"
        return "present_simple"

    if first in {"was", "were"}:
        if _is_ing_form(head_word):
            return "past_progressive"
        if _is_participle_form(head_word):
            return "past_passive"
        return "past_simple"

    if first in {"do", "does"}:
        return "present_simple"
    if first == "did":
        return "past_simple"

    return "present_simple"


class RuleBasedSyntaxAnalyzer:
    """Zero-dependency deterministic syntax analyzer for prose diagnostics."""

    def analyze_sentence(self, sentence_text: str, base_offset: int) -> SentenceAnalysis:
        raw_matches = list(_WORD_RE.finditer(sentence_text))
        tokens: list[Token] = []
        prev_lower: str | None = None
        for m in raw_matches:
            txt = m.group(0)
            low = txt.lower()
            pos = _classify_pos_hint(low, prev_lower)
            # Mixed-case acronyms (e.g., "DepEd") and mid-sentence capitalized base words
            # (e.g., product/proper names like "Create+" or "Grant") are proper nouns, not finite verbs.
            if len(txt) > 1 and any(ch.isupper() for ch in txt[1:]) and pos in {"VBD", "VBP", "VBN", "VBG"}:
                pos = "OTHER"
            elif tokens and txt[0].isupper() and pos == "VBP":
                pos = "OTHER"
            tokens.append(
                Token(
                    text=txt,
                    lower=low,
                    start=base_offset + m.start(),
                    end=base_offset + m.end(),
                    pos_hint=pos,
                )
            )
            if txt[0].isalpha():
                prev_lower = low

        # Disambiguate pre-nominal participial adjectives (e.g., "25 cited rule classes",
        # "a detailed report", "research-backed rules", "completed states",
        # "documented Philippine thesis norms", "stacked rule-of-three padding") before clause extraction.
        n_tok = len(tokens)
        for idx in range(0, n_tok - 1):
            tok = tokens[idx]
            if tok.pos_hint != "VBD" or not tok.lower.endswith("ed") or tok.lower in IRREGULAR_PAST:
                continue
            prev = tokens[idx - 1] if idx > 0 else None
            nxt = tokens[idx + 1]
            if not nxt.text[0].isalpha():
                continue
            if nxt.lower in {"versus", "vs"} and tok.lower in _COMMON_ATTRIBUTIVE_PARTICIPLES:
                tokens[idx] = Token(
                    text=tok.text,
                    lower=tok.lower,
                    start=tok.start,
                    end=tok.end,
                    pos_hint="ADJ",
                    is_finite=False,
                )
                continue
            if nxt.lower in DETERMINERS_AND_PREPS or nxt.lower in {
                "and", "or", "but", "which", "that", "who", "whom", "whose"
            }:
                continue
            if nxt.pos_hint in {"MODAL", "AUX", "ADV_ASP", "VBD", "ADV"}:
                continue
            strict_trigger = (
                prev is not None
                and (
                    prev.pos_hint == "NUM"
                    or prev.text == "-"
                    or prev.lower in _SINGULAR_DET_OR_POSS
                    or prev.lower in DETERMINERS_AND_PREPS
                )
            )
            plural_trigger = (
                prev is not None
                and prev.lower in _PLURAL_QUANTIFIERS
                and nxt.pos_hint != "VBP"
            )
            attributive_trigger = (
                tok.lower in _COMMON_ATTRIBUTIVE_PARTICIPLES
                and (
                    prev is None
                    or (
                        prev.lower not in SUBJECT_PRONOUNS
                        and prev.pos_hint != "VBD"
                        and (
                            prev.pos_hint in {"VBP", "VBG", "ADJ"}
                            or prev.lower in {"and", "or", "versus", "vs"}
                            or prev.lower in SUBORDINATORS
                            or prev.text in {",", "(", ":", "/", "-"}
                        )
                    )
                )
            )
            titlecase_modifier = (
                idx > 0
                and tok.text[0].isupper()
                and (nxt.text[0].isupper() or (prev is not None and prev.text in {"(", "/", "-"}))
            )
            if strict_trigger or plural_trigger or attributive_trigger or titlecase_modifier:
                tokens[idx] = Token(
                    text=tok.text,
                    lower=tok.lower,
                    start=tok.start,
                    end=tok.end,
                    pos_hint="ADJ",
                    is_finite=False,
                )

        # Disambiguate plural-noun homographs and nominal -tions/-sions/-ments plurals preceded by
        # an adjective/participle/numeral/preposition (e.g., "completed states", "interactive transitions").
        for idx in range(1, n_tok):
            tok = tokens[idx]
            if tok.pos_hint != "VBP":
                continue
            prev = tokens[idx - 1]
            if tok.lower == "use" and prev.lower in _NOUN_BEFORE_USE_WORDS:
                tokens[idx] = Token(
                    text=tok.text,
                    lower=tok.lower,
                    start=tok.start,
                    end=tok.end,
                    pos_hint="OTHER",
                    is_finite=False,
                )
                continue
            is_plural_noun_cand = tok.lower in _PLURAL_NOUN_HOMOGRAPHS or (
                len(tok.lower) > 6 and tok.lower.endswith(("tions", "sions", "ments"))
            )
            if not is_plural_noun_cand:
                continue
            prev_is_adj_like = len(prev.lower) > 4 and prev.lower.endswith(_ADJ_LIKE_SUFFIXES)
            if prev.pos_hint in {"ADJ", "NUM"} or prev.lower in DETERMINERS_AND_PREPS or prev_is_adj_like:
                tokens[idx] = Token(
                    text=tok.text,
                    lower=tok.lower,
                    start=tok.start,
                    end=tok.end,
                    pos_hint="OTHER",
                    is_finite=False,
                )

        # Disambiguate gerunds and infinitives (non-finite verbals, DepEd G8-G9) before clause extraction.
        for idx, tok in enumerate(tokens):
            prev = tokens[idx - 1] if idx > 0 else None
            if tok.pos_hint == "VBP" and prev is not None and prev.lower == "to":
                tokens[idx] = Token(
                    text=tok.text,
                    lower=tok.lower,
                    start=tok.start,
                    end=tok.end,
                    pos_hint=tok.pos_hint,
                    is_finite=False,
                )
            elif tok.pos_hint == "VBG":
                if prev is None or prev.lower in DETERMINERS_AND_PREPS or prev.lower in _SINGULAR_DET_OR_POSS:
                    tokens[idx] = Token(
                        text=tok.text,
                        lower=tok.lower,
                        start=tok.start,
                        end=tok.end,
                        pos_hint="VBG",
                        is_finite=False,
                    )

        clauses = self._extract_clauses(sentence_text, base_offset, tokens)
        all_chains = tuple(chain for clause in clauses for chain in clause.verb_chains)
        is_imperative = self._detect_imperative_opening(tokens)
        sentence_class = self._classify_sentence_structure(sentence_text, clauses, all_chains)
        sv_distance = self._compute_sv_distance(sentence_text, base_offset, tokens, clauses)
        opening_role = classify_opening_transition_role(sentence_text)
        comma_splice = self._detect_comma_splice(sentence_text, base_offset, all_chains, clauses)

        return SentenceAnalysis(
            tokens=tuple(tokens),
            clauses=clauses,
            verb_chains=all_chains,
            is_imperative_opening=is_imperative,
            sentence_class=sentence_class,
            subject_verb_distance=sv_distance,
            opening_transition_role=opening_role,
            has_comma_splice=comma_splice,
        )

    def _classify_sentence_structure(
        self,
        sentence_text: str,
        clauses: tuple[Clause, ...],
        all_chains: tuple[VerbChain, ...],
    ) -> str:
        if not all_chains:
            return "fragment"
        if len(clauses) == 1:
            if clauses[0].subordinator is not None:
                return "fragment"
            return "simple"
        has_sub = any(c.subordinator is not None for c in clauses)
        coord_clauses = [c for c in clauses if c.subordinator is None and c.verb_chains]
        has_coord = len(coord_clauses) >= 2 or ";" in sentence_text
        if has_sub and has_coord:
            return "compound_complex"
        if has_sub:
            return "complex"
        if has_coord:
            return "compound"
        return "simple"

    def _compute_sv_distance(
        self,
        sentence_text: str,
        base_offset: int,
        tokens: list[Token],
        clauses: tuple[Clause, ...],
    ) -> int:
        if not clauses:
            return 0
        main_clause = next((c for c in clauses if c.subordinator is None and c.verb_chains), None)
        if main_clause is None:
            main_clause = next((c for c in clauses if c.verb_chains), None)
        if main_clause is None or not main_clause.verb_chains:
            return 0
        first_vc = main_clause.verb_chains[0]
        # Skip leading comma-delimited introductory phrase / signpost that has no verb chain before comma.
        scan_start = main_clause.start
        c_rel_text = main_clause.text
        comma_pos = c_rel_text.find(",")
        if comma_pos != -1:
            comma_abs = main_clause.start + comma_pos
            if comma_abs < first_vc.start:
                # Only skip introductory phrase if it precedes the main verb (e.g., "However, ...", "In this study, ...").
                prefix_words = [
                    t
                    for t in tokens
                    if main_clause.start <= t.start < comma_abs and t.text and t.text[0].isalpha()
                ]
                if 1 <= len(prefix_words) <= 8:
                    scan_start = comma_abs + 1
        paren_depth = 0
        dist = 0
        for tok in tokens:
            if tok.start < scan_start:
                continue
            if tok.start >= first_vc.start:
                break
            if tok.text == "(":
                paren_depth += 1
                continue
            if tok.text == ")":
                paren_depth = max(0, paren_depth - 1)
                continue
            if paren_depth > 0:
                continue
            if tok.text and tok.text[0].isalnum():
                dist += 1
        return dist

    def _detect_comma_splice(
        self,
        sentence_text: str,
        base_offset: int,
        all_chains: tuple[VerbChain, ...],
        clauses: tuple[Clause, ...] = (),
    ) -> bool:
        if len(all_chains) < 2 or "," not in sentence_text:
            return False
        for m in _COMMA_SPLICE_PRONOUN_RE.finditer(sentence_text):
            comma_abs = base_offset + m.start()
            prefix = sentence_text[: m.start()]
            if prefix.count("(") > prefix.count(")"):
                continue
            has_prior_verb = any(vc.end <= comma_abs for vc in all_chains)
            if not has_prior_verb:
                continue
            before_clause = prefix.strip().lower()
            words_before = before_clause.split()
            if len(words_before) <= 3:
                continue
            # Never flag fronted subordinate or prepositional intro clauses ("Because ..., we ...", "In ..., I ...").
            if words_before[0] in _INTRO_PREPOSITIONS or any(
                before_clause.startswith(sub + " ") for sub in SUBORDINATORS
            ):
                continue
            if any(c.start <= comma_abs <= c.end and c.subordinator is not None for c in clauses):
                continue
            return True
        return False

    def _extract_clauses(
        self,
        sentence_text: str,
        base_offset: int,
        tokens: list[Token],
    ) -> tuple[Clause, ...]:
        splits = [0]
        for m in _CLAUSE_SPLIT_RE.finditer(sentence_text):
            prefix = sentence_text[: m.start()]
            if prefix.count("(") > prefix.count(")"):
                continue
            idx = m.end()
            while idx < len(sentence_text) and sentence_text[idx].isspace():
                idx += 1
            if idx < len(sentence_text):
                splits.append(idx)
        splits.append(len(sentence_text))

        clauses: list[Clause] = []
        for i in range(len(splits) - 1):
            c_start_rel = splits[i]
            c_end_rel = splits[i + 1]
            raw_slice = sentence_text[c_start_rel:c_end_rel]
            stripped = raw_slice.strip(" \t\r\n,;")
            if not stripped:
                continue
            lead_ws = len(raw_slice) - len(raw_slice.lstrip(" \t\r\n,;"))
            c_start = base_offset + c_start_rel + lead_ws
            c_end = c_start + len(stripped)
            c_tokens = [t for t in tokens if t.start >= c_start and t.end <= c_end]
            sub = self._detect_subordinator(stripped)
            chains = self._extract_verb_chains(stripped, c_tokens, tokens)

            # Split fronted subordinate clause at the comma following its verb chain ("Because X, Y.")
            if sub is not None and len(chains) >= 2 and "," in stripped:
                first_vc_end_rel = chains[0].end - c_start
                comma_rel = stripped.find(",", max(0, first_vc_end_rel))
                if comma_rel != -1 and stripped[:comma_rel].count("(") == stripped[:comma_rel].count(")"):
                    left_text = stripped[:comma_rel].strip(" \t\r\n,;")
                    right_raw = stripped[comma_rel + 1 :]
                    right_text = right_raw.strip(" \t\r\n,;")
                    if left_text and right_text:
                        l_end = c_start + len(left_text)
                        r_lead = len(right_raw) - len(right_raw.lstrip(" \t\r\n,;"))
                        r_start = c_start + comma_rel + 1 + r_lead
                        r_end = r_start + len(right_text)
                        l_toks = [t for t in c_tokens if t.start >= c_start and t.end <= l_end]
                        r_toks = [t for t in c_tokens if t.start >= r_start and t.end <= r_end]
                        l_chains = self._extract_verb_chains(left_text, l_toks, tokens)
                        r_chains = self._extract_verb_chains(right_text, r_toks, tokens)
                        if l_chains and r_chains:
                            clauses.append(Clause(text=left_text, start=c_start, end=l_end, subordinator=sub, verb_chains=l_chains))
                            clauses.append(Clause(text=right_text, start=r_start, end=r_end, subordinator=self._detect_subordinator(right_text), verb_chains=r_chains))
                            continue

            clauses.append(
                Clause(
                    text=stripped,
                    start=c_start,
                    end=c_end,
                    subordinator=sub,
                    verb_chains=chains,
                )
            )
        return tuple(clauses)

    def _detect_subordinator(self, clause_text: str) -> str | None:
        low = clause_text.lower()
        for sub in SUBORDINATORS:
            if low == sub or low.startswith(sub + " "):
                return sub
        return None

    def _extract_verb_chains(
        self,
        clause_text: str,
        tokens: list[Token],
        sentence_tokens: list[Token] | None = None,
    ) -> tuple[VerbChain, ...]:
        clause_low = clause_text.lower()
        clause_has_phrase_asp = any(p in clause_low for p in ASPECTUAL_PHRASES)
        clause_has_asp_adv = clause_has_phrase_asp or any(
            t.lower in ASPECTUAL_ADVERBS for t in tokens
        )

        chains: list[VerbChain] = []
        i = 0
        n = len(tokens)
        while i < n:
            tok = tokens[i]
            if tok.pos_hint in {"MODAL", "AUX"}:
                aux_list = [tok.lower]
                start_offset = tok.start
                end_offset = tok.end
                local_asp = False
                j = i + 1
                steps = 0
                matched_head = False
                while j < n and steps <= 5:
                    nxt = tokens[j]
                    if nxt.text in {"*", "_"}:
                        j += 1
                        continue
                    steps += 1
                    if nxt.lower in {"not", "n't", "never"} or nxt.lower in ASPECTUAL_ADVERBS or nxt.pos_hint == "ADV":
                        if nxt.lower in ASPECTUAL_ADVERBS:
                            local_asp = True
                        j += 1
                        continue
                    if nxt.pos_hint in {"MODAL", "AUX"}:
                        aux_list.append(nxt.lower)
                        end_offset = nxt.end
                        j += 1
                        continue
                    if nxt.pos_hint in {"VBG", "VBD", "VBN", "VBP"}:
                        end_offset = nxt.end
                        tense_aspect = _classify_verb_chain(aux_list, nxt.lower)
                        chain_text = " ".join(t.text for t in tokens[i : j + 1])
                        chains.append(
                            VerbChain(
                                text=chain_text,
                                start=start_offset,
                                end=end_offset,
                                auxiliaries=tuple(aux_list),
                                head_verb=nxt.lower,
                                tense_aspect=tense_aspect,
                                has_aspectual_adverb=local_asp or clause_has_asp_adv,
                            )
                        )
                        i = j + 1
                        matched_head = True
                        break
                    break

                if not matched_head:
                    # Bare copula or bare have ("was ready", "has a plan")
                    tense_aspect = _classify_verb_chain([], tok.lower)
                    if tok.lower in {"am", "is", "are", "have", "has", "do", "does"}:
                        tense_aspect = "present_simple"
                    elif tok.lower in {"was", "were", "had", "did"}:
                        tense_aspect = "past_simple"
                    elif tok.lower in MODALS:
                        tense_aspect = "future_simple" if tok.lower in {"will", "shall"} else "modal_simple"
                    chains.append(
                        VerbChain(
                            text=tok.text,
                            start=tok.start,
                            end=tok.end,
                            auxiliaries=(),
                            head_verb=tok.lower,
                            tense_aspect=tense_aspect,
                            has_aspectual_adverb=clause_has_asp_adv,
                        )
                    )
                    i += 1
                continue

            if tok.pos_hint in {"VBD", "VBP"}:
                # Skip infinitive "to + base verb" as a finite tense marker.
                if i > 0 and tokens[i - 1].lower == "to":
                    i += 1
                    continue
                # Skip likely participial adjective directly after determiner/preposition.
                if i > 0 and tokens[i - 1].lower in DETERMINERS_AND_PREPS:
                    i += 1
                    continue
                # Skip participial modifier phrases such as "Grounded in ...", "prepared by ...",
                # or "named <ProperNoun>". Guard against active past verbs after subject pronouns.
                if (
                    tok.pos_hint == "VBD"
                    and tok.lower in _PARTICIPIAL_MODIFIERS
                    and (i == 0 or tokens[i - 1].lower not in SUBJECT_PRONOUNS)
                    and i + 1 < n
                    and (
                        tokens[i + 1].lower in _MODIFIER_PREPOSITIONS
                        or (tok.lower == "named" and tokens[i + 1].text[0].isupper())
                    )
                ):
                    i += 1
                    continue
                # Skip coordinated predicate participial adjectives after a copula
                # (e.g., "are fast, offline, auditable, and tied to ...").
                if (
                    tok.pos_hint == "VBD"
                    and tok.lower.endswith("ed")
                    and tok.lower not in IRREGULAR_PAST
                    and i > 0
                    and tokens[i - 1].lower in {"and", "or"}
                    and i + 1 < n
                    and tokens[i + 1].lower in _MODIFIER_PREPOSITIONS
                ):
                    prior = [
                        t
                        for t in (sentence_tokens if sentence_tokens is not None else tokens)
                        if t.start < tok.start
                    ]
                    if any(t.lower in _COPULAR_LINKING_VERBS for t in prior):
                        i += 1
                        continue
                tense_aspect = _classify_verb_chain([], tok.lower)
                chains.append(
                    VerbChain(
                        text=tok.text,
                        start=tok.start,
                        end=tok.end,
                        auxiliaries=(),
                        head_verb=tok.lower,
                        tense_aspect=tense_aspect,
                        has_aspectual_adverb=clause_has_asp_adv,
                    )
                )
            i += 1

        return tuple(chains)

    def _detect_imperative_opening(self, tokens: list[Token]) -> bool:
        word_tokens = [t for t in tokens if t.text[0].isalpha()]
        if not word_tokens:
            return False
        first = word_tokens[0]
        if first.lower in {"please", "kindly", "always", "never", "just", "simply"} and len(word_tokens) > 1:
            candidate = word_tokens[1]
        else:
            candidate = first
        if candidate.lower in SUBJECT_PRONOUNS or candidate.lower in DETERMINERS_AND_PREPS:
            return False
        return candidate.lower in COMMON_BASE_VERBS and not candidate.lower.endswith("s")


class SpacySyntaxAnalyzer:
    """Optional spaCy-backed implementation of SyntaxAnalyzer."""

    def __init__(self, model_name: str = "en_core_web_sm") -> None:
        try:
            import spacy  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "spaCy backend requested, but `spacy` is not installed. "
                "Install with `uv sync --extra spacy` or use --backend builtin."
            ) from exc

        try:
            self._nlp = spacy.load(model_name)
        except OSError as exc:
            raise RuntimeError(
                f"spaCy model `{model_name}` is not installed. "
                f"Download it or use --backend builtin."
            ) from exc
        self._fallback = RuleBasedSyntaxAnalyzer()

    def analyze_sentence(self, sentence_text: str, base_offset: int) -> SentenceAnalysis:
        doc = self._nlp(sentence_text)
        tokens: list[Token] = []
        for tok in doc:
            if tok.is_space:
                continue
            tokens.append(
                Token(
                    text=tok.text,
                    lower=tok.lower_,
                    start=base_offset + tok.idx,
                    end=base_offset + tok.idx + len(tok.text),
                    pos_hint=tok.tag_ or tok.pos_,
                    dep=tok.dep_,
                    is_finite=(tok.morph.get("VerbForm") == ["Fin"])
                    if tok.pos_ in {"VERB", "AUX"}
                    else False,
                )
            )
        # Reuse deterministic clause and verb-chain extraction with spaCy-refined POS where helpful.
        fallback = self._fallback.analyze_sentence(sentence_text, base_offset)
        first_real = next((t for t in doc if not t.is_space and not t.is_punct), None)
        is_imp = fallback.is_imperative_opening
        if first_real is not None and first_real.tag_ == "VB" and first_real.dep_ == "ROOT":
            is_imp = True
        return SentenceAnalysis(
            tokens=tuple(tokens) if tokens else fallback.tokens,
            clauses=fallback.clauses,
            verb_chains=fallback.verb_chains,
            is_imperative_opening=is_imp,
            sentence_class=fallback.sentence_class,
            subject_verb_distance=fallback.subject_verb_distance,
            opening_transition_role=fallback.opening_transition_role,
            has_comma_splice=fallback.has_comma_splice,
        )


def get_syntax_analyzer(backend: str = "builtin") -> SyntaxAnalyzer:
    """Factory returning the requested deterministic syntax analyzer."""
    normalized = backend.strip().lower()
    if normalized == "builtin":
        return RuleBasedSyntaxAnalyzer()
    if normalized == "spacy":
        return SpacySyntaxAnalyzer()
    raise ValueError(f"Unknown syntax backend {backend!r}. Expected 'builtin' or 'spacy'.")
