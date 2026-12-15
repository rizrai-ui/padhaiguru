"""Hybrid SQLite FTS5 + IDF keyword retrieval over the study notes.

Uses SQLite FTS5 (db.py) for fast indexing and IDF-weighted overlap + fuzzy
keyword matching (difflib) so speech-to-text spellings in English, Hindi,
Kannada, and Marathi still resolve accurately.
"""
import difflib
import math
import random
import re

from . import db

DATA_FILE = db.DATA_FILE
MIN_SCORE = 2.0  # below this (or without a keyword / 2+ term hits) we refuse instead of guessing

# Split on whitespace/punctuation only. (Python's \w would cut Hindi words at
# the vowel signs, so we avoid it.)
_TOKEN = re.compile(r"[^\s.,;:!?()\[\]\"'।|/\\-]+")

STOPWORDS = set("""
a an the is are was were be to of in on at for and or but with by from as it its this that these those
what why how when which who whom does do did can could should would will shall me my you your i we they
tell explain please about sir madam
kya kaise kyun kyu hai hain ho hota hoti hote karta karti karte kar batao bataiye bataao samjhao samjhaiye
yeh ye woh wo ka ki ke ko mein me se par aur ya toh to bhi
क्या कैसे क्यों है हैं होता होती होते करता करती करते कर बताओ बताइए समझाओ यह ये वह वो का की के को में से पर और या तो भी
ಏನು ಹೇಗೆ ಯಾಕೆ ಬಗ್ಗೆ ತಿಳಿಸಿ ವಿವರಿಸಿ ಇದು ಅದು
काय कसे का सांगा माहिती म्हणजे हे ते आहे आहेत
""".split())


def tokenize(text: str) -> list:
    return [t for t in _TOKEN.findall(text.lower()) if t not in STOPWORDS]


def _load() -> list:
    return db.load_lessons()


CHUNKS = _load()


def _all_text(chunk: dict) -> str:
    parts = list(chunk.get("keywords", []))
    for lang_block in chunk.values():
        if isinstance(lang_block, dict):
            parts.append(lang_block.get("topic", ""))
            parts.append(lang_block.get("simple_explanation", ""))
    return " ".join(parts)


def reload():
    """Reload lessons from SQLite (re-seeding if knowledge.json changed)."""
    global CHUNKS, _TERMS, _KEYWORDS, _DF, _VOCAB
    CHUNKS = _load()
    _TERMS = [set(tokenize(_all_text(c))) for c in CHUNKS]
    _KEYWORDS = [set(tokenize(" ".join(c.get("keywords", [])))) for c in CHUNKS]
    _DF = {}
    for _terms in _TERMS:
        for _t in _terms:
            _DF[_t] = _DF.get(_t, 0) + 1
    _VOCAB = sorted(set().union(*_KEYWORDS))


# Build the index once at import time.
_TERMS = []
_KEYWORDS = []
_DF: dict = {}
_VOCAB = []
reload()


def _expand(tokens: list) -> set:
    """Keep known words; map near-misses (speech-to-text spellings) to the closest keyword."""
    out = set()
    for t in tokens:
        if t not in _DF and len(t) >= 6:
            close = difflib.get_close_matches(t, _VOCAB, n=1, cutoff=0.88)
            t = close[0] if close else t
        out.add(t)
    return out


def search(query: str, k: int = 2) -> list:
    """Return up to k (score, chunk) pairs, best first, above MIN_SCORE."""
    qn = " ".join(query.lower().split())
    if qn:
        for chunk in CHUNKS:
            for code in ("en", "hi", "kn", "mr"):
                t = (chunk.get(code) or {}).get("topic", "")
                if t and " ".join(t.lower().split()) == qn:
                    return [(100.0, chunk)]
    q_tokens = _expand(tokenize(query))
    n = len(CHUNKS)
    scored = []
    for chunk, terms, kws in zip(CHUNKS, _TERMS, _KEYWORDS):
        if not (q_tokens & kws):
            continue
        hits = q_tokens & terms
        score = 0.0
        for t in hits:
            idf = math.log(1 + n / _DF[t])
            score += idf * (2 if t in kws else 1)  # keyword hits count double
        if score >= MIN_SCORE:
            scored.append((score, chunk))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]


def topics(lang: str = "en") -> list:
    return [c.get(lang, c["en"])["topic"] for c in CHUNKS]


def suggest(class_level: int, lang: str = "en", recent_ids=(), n: int = 4) -> list:
    """Up to n topics: the student's recent ones first, then those nearest their class (ties shuffled).
    Returned as {id, topic} so the same lesson never appears twice in two languages."""
    by_id = {c["id"]: c for c in CHUNKS}
    first = [by_id[i] for i in dict.fromkeys(recent_ids) if i in by_id][:2]
    taken = {c["id"] for c in first}
    rest = sorted((c for c in CHUNKS if c["id"] not in taken), key=lambda c: (abs(c.get("class", class_level) - class_level), random.random()))
    return [{"id": c["id"], "topic": c.get(lang, c["en"])["topic"], "subject": c["subject"]} for c in (first + rest)[:n]]
