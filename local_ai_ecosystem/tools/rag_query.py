#!/usr/bin/env python3
"""Zero-dependency BM25 local RAG over repo docs.

Scans local_ai_ecosystem/docs (and any registered doc roots) for .md files,
builds a BM25 index in memory, and returns ranked results. No torch, no
embedding service — fully offline. Upgrade path: sentence-transformers
all-MiniLM-L6-v2 only if retrieval quality is measured insufficient.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.docs: list[tuple[str, str]] = []  # (path, text)
        self.tokenized: list[list[str]] = []
        self.df: dict[str, int] = {}
        self.idf: dict[str, float] = {}
        self.avgdl: float = 0.0

    def add(self, path: str, text: str) -> None:
        tokens = tokenize(text)
        self.docs.append((path, text))
        self.tokenized.append(tokens)
        for t in set(tokens):
            self.df[t] = self.df.get(t, 0) + 1

    def build(self) -> None:
        n = len(self.docs)
        self.avgdl = sum(len(t) for t in self.tokenized) / n if n else 0.0
        for t, df in self.df.items():
            self.idf[t] = math.log((n - df + 0.5) / (df + 0.5) + 1.0)

    def score(self, query_tokens: list[str], doc_idx: int) -> float:
        tokens = self.tokenized[doc_idx]
        dl = len(tokens)
        score = 0.0
        for q in query_tokens:
            tf = tokens.count(q)
            if tf == 0:
                continue
            idf = self.idf.get(q, 0.0)
            num = tf * (self.k1 + 1)
            denom = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl) if self.avgdl else tf
            score += idf * num / denom
        return score

    def query(self, q: str, top_k: int = 5) -> list[dict]:
        qt = tokenize(q)
        if not self.docs:
            return []
        scored = [(self.score(qt, i), i) for i in range(len(self.docs))]
        scored.sort(reverse=True)
        out = []
        for score, i in scored[:top_k]:
            path, text = self.docs[i]
            snippet = text[:400].replace("\n", " ")
            out.append({"path": path, "score": round(score, 4), "snippet": snippet})
        return out


def build_index(roots: list[str] | None = None) -> BM25Index:
    index = BM25Index()
    roots = roots or [str(Path(__file__).resolve().parent.parent / "docs")]
    for root in roots:
        rp = Path(root)
        if not rp.exists():
            continue
        for md in sorted(rp.glob("*.md")):
            try:
                text = md.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            index.add(str(md), text)
    index.build()
    return index


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: rag_query.py <query> [top_k]")
        return 2
    q = argv[1]
    top_k = int(argv[2]) if len(argv) > 2 else 5
    index = build_index()
    results = index.query(q, top_k)
    print(json.dumps({"query": q, "results": results}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
