from __future__ import annotations

import re

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "by",
    "is", "are", "was", "were", "be", "as", "at", "from", "this", "that", "it",
    "we", "you", "your", "our", "their", "will", "can", "should", "must", "have",
    "has", "had", "not", "but", "if", "than", "then", "also", "using", "use",
    "job", "role", "candidate", "required", "requirement", "experience", "year",
    "years", "etc", "including", "able", "good", "strong", "work", "working",
    "team", "skills", "skill", "knowledge", "plus", "preferred", "minimum",
}


_SUFFIXES = ("ational", "tional", "ization", "iveness", "fulness", "ousness", "ing", "tion", "ness", "ment", "ers", "ies", "ied", "ly", "ed", "es", "s")


def simple_stem(token: str) -> str:
    """Light stemmer that skips very short tokens so skill codes stay intact."""
    if len(token) <= 4 or any(ch.isdigit() for ch in token) or "+" in token:
        return token
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            return token[: -len(suffix)]
    return token


def tokenize(text: str, stem: bool = True) -> list[str]:
    text = (text or "").lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[^a-z0-9\+#\.\s]", " ", text)
    tokens = []
    for raw in text.split():
        if raw in STOPWORDS or len(raw) < 2:
            continue
        tokens.append(simple_stem(raw) if stem else raw)
    return tokens


def clean_text(text: str) -> str:
    return " ".join(tokenize(text, stem=True))


def split_skills(raw: str) -> list[str]:
    if not raw:
        return []
    parts = re.split(r"[,;/|]", raw)
    return [p.strip().lower() for p in parts if p.strip()]
