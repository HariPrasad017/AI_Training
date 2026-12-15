"""Hybrid retrieval: FAISS semantic search plus BM25 keywords, merged by rank."""
import math
import os
import re
from collections import Counter
from functools import lru_cache

import faiss
import numpy as np
from fastembed import TextEmbedding

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 8
STOPWORDS = set("a an and are at be by do does for how i in is it my of on or our the "
                "to we what when where which who will with you your company".split())


@lru_cache(maxsize=1)
def _embedder():
    path = os.getenv("EMBEDDING_MODEL_PATH")   # optional: offline copy of the model
    kwargs = {"specific_model_path": path} if path else {}
    return TextEmbedding(EMBEDDING_MODEL, **kwargs)


def embed(texts: list[str]) -> np.ndarray:
    vectors = np.array(list(_embedder().embed(texts)), dtype="float32")
    faiss.normalize_L2(vectors)
    return vectors


def _words(text: str) -> list[str]:
    return [w.rstrip("s") for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        texts = [f"{c.section}\n{c.text}" if c.section else c.text for c in chunks]
        vectors = embed(texts)
        self.faiss = faiss.IndexFlatIP(vectors.shape[1])
        self.faiss.add(vectors)
        self.counts = [Counter(_words(t)) for t in texts]
        self.avg_len = sum(sum(c.values()) for c in self.counts) / len(chunks) or 1
        self.doc_freq = Counter(w for c in self.counts for w in c)

    def _bm25(self, query: str) -> list[int]:
        n, scores = len(self.chunks), {}
        for i, counts in enumerate(self.counts):
            length = sum(counts.values())
            score = 0.0
            for w in set(_words(query)):
                if counts[w]:
                    idf = math.log(1 + (n - self.doc_freq[w] + 0.5) / (self.doc_freq[w] + 0.5))
                    score += idf * counts[w] * 2.5 / (
                        counts[w] + 1.5 * (0.25 + 0.75 * length / self.avg_len))
            if score:
                scores[i] = score
        return sorted(scores, key=scores.get, reverse=True)

    def search(self, query: str, k: int = TOP_K):
        _, ids = self.faiss.search(embed([query]), min(k * 2, len(self.chunks)))
        fused = Counter()
        for ranking in (ids[0].tolist(), self._bm25(query)[: k * 2]):
            for rank, i in enumerate(ranking):
                fused[i] += 1 / (60 + rank)    # reciprocal rank fusion
        return [self.chunks[i] for i, _ in fused.most_common(k)]
