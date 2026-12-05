"""Okapi BM25 ranking — advanced IR complement to TF-IDF cosine."""

from __future__ import annotations

import math
from collections import Counter


class BM25Okapi:
    def __init__(self, corpus: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.n = len(corpus)
        self.doc_len = [len(doc) for doc in corpus]
        self.avgdl = (sum(self.doc_len) / self.n) if self.n else 0.0
        df: dict[str, int] = {}
        for doc in corpus:
            for term in set(doc):
                df[term] = df.get(term, 0) + 1
        self.idf = {
            term: math.log((self.n - freq + 0.5) / (freq + 0.5) + 1.0)
            for term, freq in df.items()
        }
        self.doc_tf = [Counter(doc) for doc in corpus]

    def scores(self, query: list[str]) -> list[float]:
        raw: list[float] = []
        for i, tf in enumerate(self.doc_tf):
            score = 0.0
            dl = self.doc_len[i] or 1
            denom_norm = self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1))
            for term in query:
                freq = tf.get(term, 0)
                if not freq:
                    continue
                idf = self.idf.get(term, 0.0)
                score += idf * (freq * (self.k1 + 1)) / (freq + denom_norm)
            raw.append(score)
        peak = max(raw) if raw else 0.0
        if peak <= 0:
            return [0.0 for _ in raw]
        return [v / peak for v in raw]
